"""Traffic Sign Detection - Streamlit Page"""
import streamlit as st
import cv2
import numpy as np
import csv
import io
import tempfile
from pathlib import Path
import sys

# Add backend to path
backend_path = Path(__file__).parent.parent.parent.parent / "backend"
sys.path.insert(0, str(backend_path))

try:
    from modules.traffic_signs.sign_detector import TrafficSignDetector
except ImportError as e:
    st.error(f"Traffic sign module failed to import: {e}")
    st.stop()

st.set_page_config(page_title="Traffic Signs", page_icon="🛑", layout="wide")

st.title("🛑 Traffic Sign Detection")
st.markdown("Detect and classify traffic signs for smart transportation")

# Sidebar
st.sidebar.header("⚙️ Configuration")
confidence = st.sidebar.slider("Detection Confidence", 0.1, 1.0, 0.6, 0.05)
frame_step = st.sidebar.slider("Video: process every Nth frame", 1, 60, 15, help="Higher values run faster on CPU")

def sign_rows_to_csv(rows: list) -> bytes:
    buf = io.StringIO()
    fieldnames = ['frame', 'type', 'shape', 'color', 'confidence', 'bbox']
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue().encode('utf-8')

# Main area
uploaded_file = st.file_uploader(
    "Upload Road Image/Video",
    type=['jpg', 'jpeg', 'png', 'mp4'],
    help="Upload road footage containing traffic signs"
)

if uploaded_file:
    file_type = uploaded_file.type.split('/')[0]
    
    if file_type == 'image':
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📸 Original")
            file_bytes = np.asarray(bytearray(uploaded_file.getvalue()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if image is None:
                st.error("Could not decode the uploaded image. Please upload a valid JPG or PNG file.")
                st.stop()
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        if st.button("🔍 Detect Signs"):
            with st.spinner("Detecting traffic signs..."):
                try:
                    # Initialize detector
                    detector = TrafficSignDetector(confidence=confidence)
                    
                    # Detect signs
                    signs = detector.detect_signs(image)
                    
                    # Draw results
                    annotated = detector.draw_signs(image, signs)
                    
                    with col2:
                        st.subheader("✨ Detected Signs")
                        st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB))
                        
                        # Display detections
                        st.subheader("📋 Sign List")
                        for sign in signs:
                            st.write(f"🛑 **{sign['type'].replace('_', ' ').title()}** (Confidence: {sign['confidence']:.2f})")
                        
                        if signs:
                            csv_rows = [
                                {
                                    'frame': 0,
                                    'type': s['type'],
                                    'shape': s['shape'],
                                    'color': s['color'],
                                    'confidence': f"{s['confidence']:.4f}",
                                    'bbox': s['bbox'],
                                }
                                for s in signs
                            ]
                            st.download_button(
                                "📥 Download Detections CSV",
                                data=sign_rows_to_csv(csv_rows),
                                file_name="traffic_signs_detections.csv",
                                mime="text/csv",
                            )
                        else:
                            st.info("No signs detected. Try adjusting confidence.")
                        
                        # Show summary
                        summary = detector.export_summary(signs)
                        st.json(summary)
                
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🎞️ Uploaded Video")
            st.info(f"`{uploaded_file.name}` — scanning every {frame_step}th frame on CPU.")
            run_scan = st.button("🔍 Scan Video for Signs")
        if run_scan:
            temp_video = None
            try:
                tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                tfile.write(uploaded_file.getvalue())
                tfile.close()
                temp_video = Path(tfile.name)

                with st.spinner("Scanning sampled frames for traffic signs..."):
                    detector = TrafficSignDetector(confidence=confidence)
                    cap = cv2.VideoCapture(str(temp_video))
                    if not cap.isOpened():
                        st.error("Could not open uploaded video.")
                        st.stop()
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    progress = st.progress(0)
                    csv_rows = []
                    sample_annotated = None
                    frame_idx = 0
                    scanned = 0

                    while cap.isOpened():
                        ret, frame = cap.read()
                        if not ret:
                            break
                        if frame_idx % frame_step == 0:
                            signs = detector.detect_signs(frame)
                            scanned += 1
                            for s in signs:
                                csv_rows.append({
                                    'frame': frame_idx,
                                    'type': s['type'],
                                    'shape': s['shape'],
                                    'color': s['color'],
                                    'confidence': f"{s['confidence']:.4f}",
                                    'bbox': s['bbox'],
                                })
                            if signs and sample_annotated is None:
                                sample_annotated = detector.draw_signs(frame, signs)
                        frame_idx += 1
                        if total_frames > 0:
                            progress.progress(min(frame_idx / total_frames, 1.0))
                    cap.release()

                with col2:
                    st.subheader("✨ Video Scan Results")
                    st.caption(f"Scanned {scanned} of {frame_idx} frames (every {frame_step}th frame).")
                    if sample_annotated is not None:
                        st.image(cv2.cvtColor(sample_annotated, cv2.COLOR_BGR2RGB), caption="First frame with detections")
                    if csv_rows:
                        st.write(f"Found **{len(csv_rows)}** candidate sign detection(s).")
                        st.dataframe(csv_rows, use_container_width=True)
                        st.download_button(
                            "📥 Download Detections CSV",
                            data=sign_rows_to_csv(csv_rows),
                            file_name="traffic_signs_video_detections.csv",
                            mime="text/csv",
                        )
                    else:
                        st.info("No signs detected in sampled frames.")
            except Exception as e:
                st.error(f"Error: {e}")
            finally:
                if temp_video is not None:
                    temp_video.unlink(missing_ok=True)

else:
    st.info("👆 Please upload an image file")

# Supported signs
with st.expander("📖 Currently Detected Shapes & Limitations"):
    st.markdown("""
    **Currently detected (rule-based HSV color + contour shape):**
    - Red octagon → `stop`
    - Red triangle → `yield`
    - Yellow triangle → `warning`
    - Red circle → `red circle sign (unclassified)`

    **Limitations (not implemented):**
    - Speed limit number reading (OCR/CNN classifier) is not implemented.
    - Blue/pedestrian, school zone, and construction signs are not detected.
    - Confidence shown is a fixed heuristic value (0.8), not a calibrated probability.
    """)

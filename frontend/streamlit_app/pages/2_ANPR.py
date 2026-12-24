"""ANPR Module - Streamlit Page"""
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
    from modules.anpr.plate_detector import PlateDetector
except ImportError as e:
    st.error(f"ANPR module failed to import: {e}")
    st.stop()

st.set_page_config(page_title="ANPR System", page_icon="🔤", layout="wide")

st.title("🔤 ANPR - License Plate Recognition")
st.markdown("Automatic Number Plate Detection and Recognition System")

# Sidebar
st.sidebar.header("⚙️ Configuration")

# OCR Backend
ocr_backend = st.sidebar.selectbox(
    "OCR Backend",
    ["easyocr", "paddleocr", "tesseract"],
    help="EasyOCR recommended for best accuracy"
)

confidence = st.sidebar.slider("Detection Confidence", 0.1, 1.0, 0.5, 0.05)
frame_step = st.sidebar.slider("Video: process every Nth frame", 1, 60, 15, help="Higher values run faster on CPU")

@st.cache_resource
def load_plate_detector(backend_name: str, conf: float):
    return PlateDetector(ocr_backend=backend_name, confidence=conf)

def rows_to_csv(rows: list) -> bytes:
    buf = io.StringIO()
    fieldnames = ['frame', 'text', 'confidence', 'status', 'alert', 'bbox']
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue().encode('utf-8')

# Blacklist management
st.sidebar.subheader("Blacklist Management")
blacklist_input = st.sidebar.text_area(
    "Blacklist Plates (one per line)",
    "DL01AB1234\nMH02CD5678",
    height=100
)

# Main area
uploaded_file = st.file_uploader(
    "Upload Image or Video",
    type=['jpg', 'jpeg', 'png', 'mp4', 'avi'],
    help="Upload an image or video containing vehicles"
)

if uploaded_file:
    file_type = uploaded_file.type.split('/')[0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📸 Original")
        if file_type == 'image':
            # Read image via getvalue() so Streamlit reruns do not hit EOF
            file_bytes = np.asarray(bytearray(uploaded_file.getvalue()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if image is None:
                st.error("Could not decode the uploaded image. Please upload a valid JPG or PNG file.")
                st.stop()
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            if st.button("🔍 Detect Plates"):
                with st.spinner("Processing..."):
                    try:
                        # Initialize detector (cached per backend/confidence)
                        detector = load_plate_detector(ocr_backend, confidence)
                        detector.blacklist.clear()
                        detector.whitelist.clear()
                        
                        # Add blacklist
                        blacklist = [p.strip() for p in blacklist_input.split('\n') if p.strip()]
                        for plate in blacklist:
                            detector.add_to_blacklist(plate)
                        
                        # Process image
                        results = detector.process_frame(image)
                        
                        # Draw results
                        annotated = detector.draw_results(image, results)
                        
                        with col2:
                            st.subheader("✨ Results")
                            st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB))
                            
                            # Display detections
                            st.subheader("📋 Detected Plates")
                            for i, result in enumerate(results):
                                status_color = "🔴" if result['status'] == 'BLACKLIST' else "🟢"
                                st.write(f"{status_color} **{result['text']}** (Confidence: {result['confidence']:.2f})")
                                if result['status'] == 'BLACKLIST':
                                    st.error("⚠️ BLACKLIST ALERT!")
                            
                            if results:
                                csv_rows = [
                                    {
                                        'frame': 0,
                                        'text': r['text'],
                                        'confidence': f"{r['confidence']:.4f}",
                                        'status': r['status'],
                                        'alert': r['alert'],
                                        'bbox': r['bbox'],
                                    }
                                    for r in results
                                ]
                                st.download_button(
                                    "📥 Download Detections CSV",
                                    data=rows_to_csv(csv_rows),
                                    file_name="anpr_detections.csv",
                                    mime="text/csv",
                                )
                            else:
                                st.info("No plates detected. Try adjusting confidence threshold.")
                    
                    except Exception as e:
                        st.error(f"Error: {e}")
                        st.info("Make sure the required OCR backend is installed.")
        else:
            st.info(f"Uploaded video: `{uploaded_file.name}`. Click below to sample every {frame_step}th frame on CPU.")
            if st.button("🔍 Scan Video for Plates"):
                temp_video = None
                try:
                    tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                    tfile.write(uploaded_file.getvalue())
                    tfile.close()
                    temp_video = Path(tfile.name)

                    with st.spinner("Initializing OCR and scanning sampled frames..."):
                        detector = load_plate_detector(ocr_backend, confidence)
                        detector.blacklist.clear()
                        detector.whitelist.clear()
                        blacklist = [p.strip() for p in blacklist_input.split('\n') if p.strip()]
                        for plate in blacklist:
                            detector.add_to_blacklist(plate)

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
                                results = detector.process_frame(frame)
                                scanned += 1
                                for r in results:
                                    csv_rows.append({
                                        'frame': frame_idx,
                                        'text': r['text'],
                                        'confidence': f"{r['confidence']:.4f}",
                                        'status': r['status'],
                                        'alert': r['alert'],
                                        'bbox': r['bbox'],
                                    })
                                if results and sample_annotated is None:
                                    sample_annotated = detector.draw_results(frame, results)
                            frame_idx += 1
                            if total_frames > 0:
                                progress.progress(min(frame_idx / total_frames, 1.0))
                        cap.release()

                    with col2:
                        st.subheader("✨ Video Scan Results")
                        st.caption(f"Scanned {scanned} of {frame_idx} frames (every {frame_step}th frame).")
                        if sample_annotated is not None:
                            st.image(cv2.cvtColor(sample_annotated, cv2.COLOR_BGR2RGB), caption="First frame with plate detections")
                        if csv_rows:
                            st.write(f"Found **{len(csv_rows)}** plate detection(s).")
                            st.dataframe(csv_rows, use_container_width=True)
                            st.download_button(
                                "📥 Download Detections CSV",
                                data=rows_to_csv(csv_rows),
                                file_name="anpr_video_detections.csv",
                                mime="text/csv",
                            )
                        else:
                            st.info("No plates detected in sampled frames. Try lowering confidence or frame step.")
                except Exception as e:
                    st.error(f"Error: {e}")
                finally:
                    if temp_video is not None:
                        temp_video.unlink(missing_ok=True)

else:
    st.info("👆 Please upload an image or video file")

# Help section
with st.expander("ℹ️ Help"):
    st.markdown("""
    **ANPR System Guide:**
    
    **Features:**
    - Automatic plate detection
    - OCR with multiple backends
    - Blacklist/whitelist management
    - Multi-format support
    
    **Supported Formats:**
    - Indian plates (e.g., DL01AB1234)
    - US plates
    - European plates
    
    **Installation:**
    ```bash
    # EasyOCR (recommended)
    pip install easyocr
    
    # PaddleOCR
    pip install paddleocr paddlepaddle
    
    # Tesseract
    apt-get install tesseract-ocr
    pip install pytesseract
    ```
    
    **Tips:**
    - Use high-resolution images for better accuracy
    - Ensure good lighting
    - EasyOCR provides best accuracy
    - Add known plates to blacklist for alerts
    """)

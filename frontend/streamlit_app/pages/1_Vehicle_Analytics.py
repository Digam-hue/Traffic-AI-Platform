# """Vehicle Analytics Module - Streamlit Page"""
# import streamlit as st
# import cv2
# import numpy as np
# from pathlib import Path
# import sys
# import tempfile
# import time

# #Add backend to path
# backend_path = Path(__file__).parent.parent.parent.parent / "backend"
# sys.path.insert(0, str(backend_path))

# from modules.vehicle_analytics.detector import VehicleDetector
# from modules.vehicle_analytics.counter import VehicleCounter
# from modules.vehicle_analytics.speed_estimator import SpeedEstimator

# st.set_page_config(page_title="Vehicle Analytics", page_icon="🚗", layout="wide")

# st.title("🚗 Vehicle Analytics System")
# st.markdown("Advanced vehicle detection, counting, and speed estimation")
# # Sidebar configuration
# st.sidebar.header("⚙️ Configuration")

# # Video source
# source_type = st.sidebar.radio("Video Source", ["Upload File", "Webcam", "RTSP Stream"])

# video_file = None
# if source_type == "Upload File":
#     video_file = st.sidebar.file_uploader("Upload Video", type=['mp4', 'avi', 'mov', 'mkv'])
# elif source_type == "RTSP Stream":
#     rtsp_url = st.sidebar.text_input("RTSP URL", "rtsp://example.com/stream")

# # Detection settings
# st.sidebar.subheader("Detection Settings")
# confidence = st.sidebar.slider("Confidence Threshold", 0.1, 1.0, 0.3, 0.05)
# enable_tracking = st.sidebar.checkbox("Enable Tracking", value=True)

# # Counting configuration
# st.sidebar.subheader("Counting Configuration")
# road_type = st.sidebar.selectbox("Road Type", ["1-way", "2-way"])
# num_lines = st.sidebar.number_input("Number of Counting Lines", 1, 4, 1)

# # Speed estimation
# st.sidebar.subheader("Speed Estimation")
# enable_speed = st.sidebar.checkbox("Enable Speed Estimation", value=True)
# if enable_speed:
#     fps = st.sidebar.number_input("Video FPS", 1, 120, 30)
#     pixels_per_meter = st.sidebar.number_input("Pixels per Meter", 1.0, 500.0, 50.0, 1.0)
#     speed_limit = st.sidebar.number_input("Speed Limit (km/h)", 10, 200, 50, 5)

# # Main area
# col1, col2 = st.columns([2, 1])
# with col1:
#     st.subheader("📹 Video Processing")
    
#     if video_file is None and source_type == "Upload File":
#         st.info("👆 Please upload a video file from the sidebar")
#     else:
#         # --- 1. Define paths logic ---
#         if "processing_complete" not in st.session_state:
#             st.session_state.processing_complete = False
#             st.session_state.output_video = None
#             st.session_state.output_csv = None

#         # --- 2. Start Button Logic ---
#         if st.button("🚀 Start Processing", type="primary"):
#             with st.spinner("Processing video..."):
#                 # ... [Keep your existing temp file creation code here] ...
#                 if source_type == "Upload File":
#                     tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
#                     tfile.write(video_file.read())
#                     video_path = tfile.name
#                 elif source_type == "Webcam":
#                     video_path = 0
#                 else:
#                     video_path = rtsp_url
                
#                 # Initialize modules
#                 detector = VehicleDetector(confidence=confidence)
#                 counting_lines = [{'name': 'Line 1', 'start': (100, 300), 'end': (700, 300)}]
#                 counter = VehicleCounter(counting_lines, road_type)
#                 if enable_speed:
#                     speed_est = SpeedEstimator(fps, pixels_per_meter, speed_limit)
                
#                 # Video Setup
#                 cap = cv2.VideoCapture(video_path)
#                 frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#                 frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#                 total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                
#                 # Output Setup
#                 output_path = Path("outputs") / f"processed_{int(time.time())}.mp4"
#                 output_path.parent.mkdir(exist_ok=True)
#                 fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#                 out = cv2.VideoWriter(str(output_path), fourcc, fps, (frame_width, frame_height))
                
#                 # Loop
#                 progress_bar = st.progress(0)
#                 frame_count = 0
                
#                 while cap.isOpened():
#                     ret, frame = cap.read()
#                     if not ret: break
                    
#                     # [Processing Logic]
#                     detections = detector.detect(frame, track=enable_tracking)
#                     counter.update(detections)
#                     if enable_speed: speed_est.update(detections, frame_count)
                    
#                     # [Drawing Logic]
#                     annotated = detector.draw_detections(frame, detections)
#                     annotated = counter.draw_lines(annotated)
#                     if enable_speed: annotated = speed_est.draw_speeds(annotated, detections)
                    
#                     out.write(annotated)
#                     frame_count += 1
#                     progress_bar.progress(frame_count / total_frames)
                
#                 cap.release()
#                 out.release()
                
#                 # Export CSV
#                 csv_path = output_path.with_suffix('.csv')
#                 if enable_speed:
#                     speed_est.export_violations_csv(str(csv_path))

#                 # --- 3. Save to Session State (The Fix) ---
#                 st.session_state.processing_complete = True
#                 st.session_state.output_video = str(output_path)
#                 st.session_state.output_csv = str(csv_path)
#                 st.success("✅ Processing complete!")

#         # --- 4. Display Download Buttons (Outside the button block) ---
#         if st.session_state.processing_complete:
#             st.divider()
#             st.subheader("📥 Downloads")
            
#             # Video Player
#             st.video(st.session_state.output_video)
            
#             # Video Download
#             with open(st.session_state.output_video, 'rb') as f:
#                 st.download_button(
#                     label="🎥 Download Processed Video",
#                     data=f,
#                     file_name=Path(st.session_state.output_video).name,
#                     mime="video/mp4",
#                     key="dl_video"
#                 )
            
#             # CSV Download
#             if Path(st.session_state.output_csv).exists():
#                 with open(st.session_state.output_csv, 'rb') as f:
#                     st.download_button(
#                         label="📊 Download Violations CSV",
#                         data=f,
#                         file_name=Path(st.session_state.output_csv).name,
#                         mime="text/csv",
#                         key="dl_csv"
#                     )
# with col2:
#     st.subheader("📊 Statistics")
    
#     # Placeholder for real-time stats
#     st.metric("Total Vehicles", "0")
#     st.metric("Cars", "0")
#     st.metric("Trucks", "0")
#     st.metric("Violations", "0")
    
#     st.subheader("ℹ️ Help")
#     with st.expander("How to use"):
#         st.markdown("""
#         **Step-by-step guide:**
        
#         1. Upload a video file
#         2. Configure detection settings
#         3. Set counting lines (automatic for demo)
#         4. Enable speed estimation if needed
#         5. Click "Start Processing"
#         6. Download results
        
#         **Tips:**
#         - Higher confidence = fewer false positives
#         - Calibrate pixels_per_meter for accuracy
#         - Use GPU for faster processing
#         """)

"""Vehicle Analytics Module - Streamlit Page"""
import streamlit as st
import cv2
import numpy as np
from pathlib import Path
import sys
import csv
import tempfile
import time
import shutil
import subprocess

# Add backend to path
project_root = Path(__file__).resolve().parents[3]
backend_path = project_root / "backend"
outputs_dir = project_root / "outputs"
sys.path.insert(0, str(backend_path))

def transcode_to_h264(input_path: Path) -> Path:
    """Re-encode OpenCV mp4v output to browser-playable H.264 MP4 when ffmpeg is available."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return input_path
    h264_path = input_path.with_name(f"{input_path.stem}_h264.mp4")
    cmd = [
        ffmpeg, "-y", "-i", str(input_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an",
        str(h264_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0 and h264_path.exists() and h264_path.stat().st_size > 0:
        input_path.unlink(missing_ok=True)
        h264_path.rename(input_path)
    else:
        h264_path.unlink(missing_ok=True)
    return input_path

from modules.vehicle_analytics.detector import VehicleDetector
from modules.vehicle_analytics.counter import VehicleCounter
from modules.vehicle_analytics.speed_estimator import SpeedEstimator

st.set_page_config(page_title="Vehicle Analytics", page_icon="🚗", layout="wide")

st.title("🚗 Vehicle Analytics System")
st.markdown("2-Way Traffic Counting & Classification")

# --- SIDEBAR CONFIGURATION ---
st.sidebar.header("⚙️ Configuration")

# 1. Video Source
source_type = st.sidebar.radio("Video Source", ["Upload File", "Webcam", "RTSP Stream"])

video_file = None
rtsp_url = None
if source_type == "Upload File":
    video_file = st.sidebar.file_uploader("Upload Video", type=['mp4', 'avi', 'mov', 'mkv'])
elif source_type == "RTSP Stream":
    rtsp_url = st.sidebar.text_input("RTSP URL", "rtsp://example.com/stream")

# 2. Line Configuration (The New Part)
st.sidebar.subheader("🛣️ Road & Lines Setup")
road_type = st.sidebar.selectbox("Road Type", ["2-way", "1-way"])

st.sidebar.info("Adjust coordinates to match your video resolution (usually 1920x1080 or 1280x720).")

# Line 1 Settings (Usually Left Lane / Incoming)
st.sidebar.markdown("**Line 1 (e.g., Left Lane)**")
l1_x1 = st.sidebar.number_input("L1 Start X", 0, 3840, 100)
l1_y1 = st.sidebar.number_input("L1 Start Y", 0, 2160, 500)
l1_x2 = st.sidebar.number_input("L1 End X", 0, 3840, 900)
l1_y2 = st.sidebar.number_input("L1 End Y", 0, 2160, 500)

# Line 2 Settings (Usually Right Lane / Outgoing)
st.sidebar.markdown("**Line 2 (e.g., Right Lane)**")
l2_x1 = st.sidebar.number_input("L2 Start X", 0, 3840, 950)
l2_y1 = st.sidebar.number_input("L2 Start Y", 0, 2160, 500)
l2_x2 = st.sidebar.number_input("L2 End X", 0, 3840, 1800)
l2_y2 = st.sidebar.number_input("L2 End Y", 0, 2160, 500)

# 3. Detection Settings
st.sidebar.subheader("🧠 AI Settings")
confidence = st.sidebar.slider("Confidence", 0.1, 1.0, 0.3, 0.05)
enable_tracking = st.sidebar.checkbox("Enable Tracking", value=True)

# 4. Speed Settings
st.sidebar.subheader("🚀 Speed Settings")
enable_speed = st.sidebar.checkbox("Enable Speed Estimation", value=True)
pixels_per_meter = 20.0
speed_limit = 50
if enable_speed:
    pixels_per_meter = st.sidebar.number_input("Pixels per Meter", 1.0, 500.0, 20.0, 1.0)
    speed_limit = st.sidebar.number_input("Speed Limit (km/h)", 10, 200, 50, 5)
    st.sidebar.caption("Speeds are uncalibrated estimates unless PPM matches your camera perspective.")

# --- MAIN PAGE LAYOUT ---
col1, col2 = st.columns([2, 1])

# Initialize Session State (To fix disappearing buttons)
if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False
    st.session_state.output_video = None
    st.session_state.output_csv = None
    st.session_state.output_counts_csv = None
    st.session_state.video_fps = None
    st.session_state.final_counts = {}

with col1:
    st.subheader("📹 Processing")

    if st.button("🚀 Start Processing", type="primary"):
        # Validate inputs
        video_path = None
        temp_upload_path = None
        if source_type == "Upload File" and video_file:
            tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
            tfile.write(video_file.read())
            tfile.close()
            video_path = tfile.name
            temp_upload_path = Path(tfile.name)
        elif source_type == "Webcam":
            video_path = 0
        elif source_type == "RTSP Stream":
            video_path = rtsp_url
        
        if video_path is None:
            st.error("Please upload a video or check source.")
        else:
            try:
                with st.spinner("Initializing AI Models..."):
                    # 1. Setup Detector
                    detector = VehicleDetector(confidence=confidence)
                    
                    # 2. Setup Counter with User Defined Lines
                    counting_lines = [
                        {'name': 'Line 1 (Left)', 'start': (l1_x1, l1_y1), 'end': (l1_x2, l1_y2)},
                        {'name': 'Line 2 (Right)', 'start': (l2_x1, l2_y1), 'end': (l2_x2, l2_y2)}
                    ]
                    counter = VehicleCounter(counting_lines, road_type)
                    
                    # 3. Open Video
                    cap = cv2.VideoCapture(video_path)
                    if not cap.isOpened():
                        st.error("Could not open video source.")
                        st.stop()
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    if not fps or fps <= 0 or np.isnan(fps):
                        fps = 30.0
                        st.warning("Could not read video FPS; defaulting to 30.0 FPS.")
                    
                    # 4. Setup Speed
                    speed_est = None
                    if enable_speed:
                        speed_est = SpeedEstimator(fps, pixels_per_meter, speed_limit)
                    
                    # 5. Prepare Output
                    outputs_dir.mkdir(parents=True, exist_ok=True)
                    output_path = outputs_dir / f"processed_{int(time.time())}.mp4"
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
                    if not out.isOpened():
                        cap.release()
                        st.error("Could not create output video file.")
                        st.stop()

                    # 6. Process Loop
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    frame_count = 0
                    stats_update_interval = 10
                    full_counts = counter.get_counts()
                    
                    # Placeholder for live stats
                    stats_placeholder = col2.empty()

                    while cap.isOpened():
                        ret, frame = cap.read()
                        if not ret:
                            break

                        # AI Detection
                        detections = detector.detect(frame, track=enable_tracking)
                        
                        # Update Logic
                        counter.update(detections)
                        full_counts = counter.get_counts()
                        
                        if enable_speed:
                            speed_est.update(detections, frame_count)
                        
                        # Draw Visuals
                        annotated = detector.draw_detections(frame, detections)
                        annotated = counter.draw_lines(annotated)
                        if enable_speed:
                            annotated = speed_est.draw_speeds(annotated, detections)
                        
                        # Save Frame
                        out.write(annotated)
                        
                        # Update UI Progress
                        frame_count += 1
                        if total_frames > 0:
                            progress_bar.progress(min(frame_count / total_frames, 1.0))
                        
                        # Update live stats every N frames instead of every frame
                        if frame_count % stats_update_interval == 0 or (total_frames > 0 and frame_count == total_frames):
                            with stats_placeholder.container():
                                st.subheader("📊 Live Statistics")
                                st.caption(f"Frame {frame_count}" + (f" / {total_frames}" if total_frames > 0 else "") + f" • {fps:.2f} FPS")
                                
                                # Line 1 Stats
                                st.markdown("### ⬅️ Line 1 (Left)")
                                c1 = full_counts.get('Line 1 (Left)', {})
                                cols = st.columns(4)
                                cols[0].metric("🚗 Car", c1.get('car', 0))
                                cols[1].metric("🚌 Bus", c1.get('bus', 0))
                                cols[2].metric("🚛 Truck", c1.get('truck', 0))
                                cols[3].metric("🏍️ Bike", c1.get('motorcycle', 0))
                                
                                # Line 2 Stats
                                st.markdown("### ➡️ Line 2 (Right)")
                                c2 = full_counts.get('Line 2 (Right)', {})
                                cols2 = st.columns(4)
                                cols2[0].metric("🚗 Car", c2.get('car', 0))
                                cols2[1].metric("🚌 Bus", c2.get('bus', 0))
                                cols2[2].metric("🚛 Truck", c2.get('truck', 0))
                                cols2[3].metric("🏍️ Bike", c2.get('motorcycle', 0))

                    # Cleanup
                    cap.release()
                    out.release()

                    if frame_count == 0:
                        output_path.unlink(missing_ok=True)
                        st.error("No frames were read from the video.")
                        st.stop()

                    # Re-encode to H.264 for browser playback
                    status_text.text("Encoding video for browser playback...")
                    output_path = transcode_to_h264(output_path)
                    status_text.empty()
                    
                    # Generate violations CSV
                    csv_path = output_path.with_suffix('.csv')
                    if enable_speed:
                        speed_est.export_violations_csv(str(csv_path))

                    # Generate vehicle count summary CSV
                    counts_csv_path = output_path.with_name(f"{output_path.stem}_counts.csv")
                    with open(counts_csv_path, 'w', newline='') as f:
                        fieldnames = ['line_name', 'car', 'bus', 'truck', 'motorcycle', 'up', 'down', 'total']
                        writer = csv.DictWriter(f, fieldnames=fieldnames)
                        writer.writeheader()
                        for line_name, counts in full_counts.items():
                            writer.writerow({
                                'line_name': line_name,
                                'car': counts.get('car', 0),
                                'bus': counts.get('bus', 0),
                                'truck': counts.get('truck', 0),
                                'motorcycle': counts.get('motorcycle', 0),
                                'up': counts.get('up', 0),
                                'down': counts.get('down', 0),
                                'total': counts.get('total', 0),
                            })

                    # SAVE STATE (Fix for disappearing buttons)
                    st.session_state.processing_complete = True
                    st.session_state.output_video = str(output_path)
                    st.session_state.output_csv = str(csv_path)
                    st.session_state.output_counts_csv = str(counts_csv_path)
                    st.session_state.video_fps = fps
                    st.session_state.final_counts = full_counts
                    
                    st.success(f"✅ Processing Complete! ({frame_count} frames @ {fps:.2f} FPS)")
            except Exception as e:
                st.error(f"Processing failed: {e}")
            finally:
                if temp_upload_path is not None:
                    temp_upload_path.unlink(missing_ok=True)

    # --- DOWNLOAD SECTION (Always Visible if Processed) ---
    if st.session_state.processing_complete:
        st.divider()
        st.subheader("📥 Downloads")
        
        # Display Final Video
        st.video(st.session_state.output_video)
        
        c1, c2, c3 = st.columns(3)
        with c1:
            with open(st.session_state.output_video, 'rb') as f:
                st.download_button("🎥 Download Video", f, file_name="traffic_analysis.mp4", mime="video/mp4")
        
        with c2:
            if st.session_state.output_csv and Path(st.session_state.output_csv).exists():
                with open(st.session_state.output_csv, 'rb') as f:
                    st.download_button("⚠️ Speed Violations CSV", f, file_name="speed_violations.csv", mime="text/csv")

        with c3:
            if st.session_state.get("output_counts_csv") and Path(st.session_state.output_counts_csv).exists():
                with open(st.session_state.output_counts_csv, 'rb') as f:
                    st.download_button("📊 Count Summary CSV", f, file_name="vehicle_counts.csv", mime="text/csv")

# --- STATIC STATS (Show final results if processing done) ---
if st.session_state.processing_complete:
    with col2:
        # If we re-run the script, we reprint the final stats so they don't disappear
        st.subheader("📊 Final Results")
        final = st.session_state.final_counts
        
        st.markdown("### ⬅️ Line 1 (Left)")
        c1 = final.get('Line 1 (Left)', {})
        st.write(f"Total: {c1.get('total', 0)}")
        st.write(f"🚗 {c1.get('car', 0)} | 🚌 {c1.get('bus', 0)} | 🚛 {c1.get('truck', 0)} | 🏍️ {c1.get('motorcycle', 0)}")
        
        st.divider()
        
        st.markdown("### ➡️ Line 2 (Right)")
        c2 = final.get('Line 2 (Right)', {})
        st.write(f"Total: {c2.get('total', 0)}")
        st.write(f"🚗 {c2.get('car', 0)} | 🚌 {c2.get('bus', 0)} | 🚛 {c2.get('truck', 0)} | 🏍️ {c2.get('motorcycle', 0)}")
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

def probe_video_metadata(video_path, cap_fps: float, cap_total_frames: int):
    """Sanity-check OpenCV FPS/frame count; fall back to ffprobe for VFR/1000-fps containers."""
    bad_fps = (not cap_fps) or np.isnan(cap_fps) or cap_fps <= 0 or cap_fps > 120
    if not bad_fps:
        return float(cap_fps), int(cap_total_frames), False

    real_fps = None
    real_total = 0
    ffprobe = shutil.which("ffprobe")
    if ffprobe and isinstance(video_path, str):
        cmd = [
            ffprobe, "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=avg_frame_rate,r_frame_rate,duration,nb_frames",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1", video_path
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            kv = {}
            for line in res.stdout.splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    kv[k.strip()] = v.strip()
            for key in ("avg_frame_rate", "r_frame_rate"):
                rate = kv.get(key, "")
                if "/" in rate:
                    num, den = rate.split("/", 1)
                    try:
                        n_val, d_val = float(num), float(den)
                        if d_val > 0:
                            cand = n_val / d_val
                            if 1.0 <= cand <= 120.0:
                                real_fps = cand
                                break
                    except ValueError:
                        pass
            nb = kv.get("nb_frames", "")
            if nb.isdigit() and int(nb) > 0:
                real_total = int(nb)
            elif real_fps:
                dur_str = kv.get("duration", "")
                try:
                    dur = float(dur_str)
                    if dur > 0:
                        real_total = int(round(dur * real_fps))
                except ValueError:
                    pass

    if real_fps is None:
        real_fps = 30.0
    return float(real_fps), int(real_total), True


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

# 2. Line Configuration
st.sidebar.subheader("🛣️ Road & Lines Setup")
road_type = st.sidebar.selectbox("Road Type", ["2-way", "1-way"])
auto_lines = st.sidebar.checkbox(
    "Auto-place lines from video size", value=True,
    help="Places counting lines proportionally at 65% height so they fit any resolution."
)

if not auto_lines:
    st.sidebar.info("Adjust coordinates to match your video resolution.")
    st.sidebar.markdown("**Line 1 (e.g., Left Lane)**")
    l1_x1 = st.sidebar.number_input("L1 Start X", 0, 3840, 100)
    l1_y1 = st.sidebar.number_input("L1 Start Y", 0, 2160, 500)
    l1_x2 = st.sidebar.number_input("L1 End X", 0, 3840, 900)
    l1_y2 = st.sidebar.number_input("L1 End Y", 0, 2160, 500)

    if road_type == "2-way":
        st.sidebar.markdown("**Line 2 (e.g., Right Lane)**")
        l2_x1 = st.sidebar.number_input("L2 Start X", 0, 3840, 950)
        l2_y1 = st.sidebar.number_input("L2 Start Y", 0, 2160, 500)
        l2_x2 = st.sidebar.number_input("L2 End X", 0, 3840, 1800)
        l2_y2 = st.sidebar.number_input("L2 End Y", 0, 2160, 500)

# 3. Detection Settings
st.sidebar.subheader("🧠 AI Settings")
models_dir = project_root / "ml_models"
available_models = sorted(
    [p for p in models_dir.glob("*.pt") if p.stat().st_size > 0],
    key=lambda p: p.name
) if models_dir.exists() else []
model_names = [p.name for p in available_models]
default_idx = model_names.index("yolov8n.pt") if "yolov8n.pt" in model_names else 0
selected_model_name = st.sidebar.selectbox(
    "YOLO Model Weights",
    model_names if model_names else ["yolov8n.pt"],
    index=default_idx,
    help="Drop any .pt weights file (e.g. best.pt or yolov8s.pt) into ml_models/."
)
selected_model_path = str(models_dir / selected_model_name)

confidence = st.sidebar.slider("Confidence", 0.1, 1.0, 0.3, 0.05)
enable_tracking = st.sidebar.checkbox("Enable Tracking", value=True)
min_y_ratio = st.sidebar.slider(
    "Ignore detections above top % (horizon filter)", 0, 60, 0, 5,
    help="Filters out tiny distant vehicles near the sky/bridge."
) / 100.0
mask_file = st.sidebar.file_uploader(
    "Optional ROI Mask (PNG/JPG)", type=['png', 'jpg', 'jpeg'],
    help="White areas are analyzed; black areas (trees, sky, opposite lanes) are ignored."
)
frame_step = st.sidebar.slider(
    "Process every Nth frame", 1, 10, 2,
    help="2 = twice as fast on CPU; 1 = process every frame."
)
show_live_preview = st.sidebar.checkbox("Show live detection preview", value=True)
preview_interval = st.sidebar.slider(
    "Live preview update every N processed frames", 1, 15, 3
)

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
            tfile.write(video_file.getvalue())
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
                    detector = VehicleDetector(model_path=selected_model_path, confidence=confidence)
                    
                    # 2. Open Video first so auto-lines and ROI mask match its resolution
                    cap = cv2.VideoCapture(video_path)
                    if not cap.isOpened():
                        st.error("Could not open video source.")
                        st.stop()
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    raw_total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    raw_fps = cap.get(cv2.CAP_PROP_FPS)

                    # 3. Setup Counting Lines (proportional or manual)
                    if auto_lines:
                        base_y = int(height * 0.65)
                        if road_type == "1-way":
                            counting_lines = [
                                {'name': 'Line 1 (Left)', 'start': (int(width * 0.10), base_y), 'end': (int(width * 0.90), base_y)}
                            ]
                        else:
                            counting_lines = [
                                {'name': 'Line 1 (Left)', 'start': (int(width * 0.05), base_y), 'end': (int(width * 0.48), base_y)},
                                {'name': 'Line 2 (Right)', 'start': (int(width * 0.52), base_y), 'end': (int(width * 0.95), base_y)},
                            ]
                    else:
                        counting_lines = [
                            {'name': 'Line 1 (Left)', 'start': (l1_x1, l1_y1), 'end': (l1_x2, l1_y2)}
                        ]
                        if road_type == "2-way":
                            counting_lines.append(
                                {'name': 'Line 2 (Right)', 'start': (l2_x1, l2_y1), 'end': (l2_x2, l2_y2)}
                            )
                    counter = VehicleCounter(counting_lines, road_type)

                    # Decode optional ROI mask once and resize to video dimensions
                    roi_mask = None
                    if mask_file is not None:
                        mask_bytes = np.asarray(bytearray(mask_file.getvalue()), dtype=np.uint8)
                        decoded_mask = cv2.imdecode(mask_bytes, cv2.IMREAD_COLOR)
                        if decoded_mask is None:
                            st.warning("Could not decode ROI mask image; processing full frame.")
                        else:
                            roi_mask = cv2.resize(decoded_mask, (width, height))

                    fps, total_frames, used_fallback = probe_video_metadata(video_path, raw_fps, raw_total_frames)
                    if used_fallback:
                        st.warning(
                            f"OpenCV reported unusual metadata ({raw_fps:.1f} FPS / {raw_total_frames} frames). "
                            f"Using {fps:.2f} FPS" + (f" (~{total_frames} frames)." if total_frames > 0 else ".")
                        )

                    effective_fps = fps / frame_step
                    
                    # 4. Setup Speed (use effective_fps so speed stays accurate when skipping frames)
                    speed_est = None
                    if enable_speed:
                        speed_est = SpeedEstimator(effective_fps, pixels_per_meter, speed_limit)
                    
                    # 5. Prepare Output
                    outputs_dir.mkdir(parents=True, exist_ok=True)
                    output_path = outputs_dir / f"processed_{int(time.time())}.mp4"
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(str(output_path), fourcc, effective_fps, (width, height))
                    if not out.isOpened():
                        cap.release()
                        st.error("Could not create output video file.")
                        st.stop()

                    # 6. Process Loop
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    preview_placeholder = st.empty()
                    raw_frame_idx = 0
                    frame_count = 0
                    stats_update_interval = 5
                    full_counts = counter.get_counts()
                    
                    # Placeholder for live stats
                    stats_placeholder = col2.empty()

                    while cap.isOpened():
                        if frame_step > 1 and (raw_frame_idx % frame_step != 0):
                            if not cap.grab():
                                break
                            raw_frame_idx += 1
                            continue

                        ret, frame = cap.read()
                        if not ret:
                            break
                        raw_frame_idx += 1

                        # Apply optional ROI mask for detection only; draw on clean original frame
                        detect_frame = cv2.bitwise_and(frame, roi_mask) if roi_mask is not None else frame
                        detections = detector.detect(detect_frame, track=enable_tracking, min_y_ratio=min_y_ratio)
                        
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
                            progress_bar.progress(min(raw_frame_idx / total_frames, 1.0))

                        # Live detection preview
                        if show_live_preview and (frame_count == 1 or frame_count % preview_interval == 0):
                            preview_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                            preview_placeholder.image(
                                preview_rgb,
                                caption=f"Live Detection — Processed {frame_count} (source frame {raw_frame_idx})",
                                use_column_width=True,
                            )
                        
                        # Update live stats every N processed frames
                        if frame_count == 1 or frame_count % stats_update_interval == 0 or (total_frames > 0 and raw_frame_idx >= total_frames):
                            with stats_placeholder.container():
                                st.subheader("📊 Live Statistics")
                                frame_label = f"Source {raw_frame_idx}" + (f" / ~{total_frames}" if total_frames > 0 else "")
                                st.caption(f"{frame_label} • Processed {frame_count} • {fps:.2f} FPS (every {frame_step}f)")
                                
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
                    preview_placeholder.empty()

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
"""
Traffic AI Platform - Main Dashboard
Unified interface for all traffic analysis modules
"""
import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

# Page configuration
st.set_page_config(
    page_title="Traffic AI Platform",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean, minimal single-file CSS (works smoothly in Streamlit dark & light themes)
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1180px;
    }
    .hero {
        padding: 2rem 2.2rem;
        border-radius: 16px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.35), rgba(15, 23, 42, 0.55));
        margin-bottom: 1.75rem;
    }
    .hero-title {
        font-size: 2.35rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0 0 0.45rem 0;
        line-height: 1.15;
    }
    .hero-sub {
        font-size: 1.02rem;
        opacity: 0.85;
        margin: 0;
        max-width: 680px;
    }
    .section-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        opacity: 0.65;
        margin: 1.25rem 0 0.75rem 0;
    }
    .module-card {
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 14px;
        padding: 1.25rem 1.25rem 1rem 1.25rem;
        background: rgba(148, 163, 184, 0.06);
        min-height: 175px;
        transition: border-color 0.2s ease, transform 0.2s ease;
        margin-bottom: 0.6rem;
    }
    .module-card:hover {
        border-color: rgba(96, 165, 250, 0.55);
        transform: translateY(-2px);
    }
    .module-card.muted {
        opacity: 0.68;
    }
    .module-card.muted:hover {
        border-color: rgba(148, 163, 184, 0.28);
        transform: none;
    }
    .module-title {
        font-size: 1.15rem;
        font-weight: 600;
        margin: 0.35rem 0 0.45rem 0;
    }
    .module-desc {
        font-size: 0.9rem;
        opacity: 0.82;
        line-height: 1.48;
        margin: 0;
    }
    .badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.18rem 0.58rem;
        border-radius: 999px;
        letter-spacing: 0.03em;
    }
    .badge-ok {
        background: rgba(34, 197, 94, 0.18);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.35);
    }
    .badge-exp {
        background: rgba(245, 158, 11, 0.18);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.35);
    }
    .badge-soon {
        background: rgba(148, 163, 184, 0.16);
        color: #cbd5e1;
        border: 1px solid rgba(148, 163, 184, 0.28);
    }
    .status-tile {
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 1rem 1.1rem;
        background: rgba(148, 163, 184, 0.05);
    }
    .status-label {
        font-size: 0.78rem;
        opacity: 0.7;
        margin-bottom: 0.25rem;
    }
    .status-value {
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0;
    }
    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    div.stButton > button:hover:not(:disabled) {
        transform: translateY(-1px);
    }
    .footer-note {
        text-align: center;
        font-size: 0.85rem;
        opacity: 0.6;
        padding-top: 1.25rem;
    }
</style>
""", unsafe_allow_html=True)

# Hero header
st.markdown("""
<div class="hero">
    <div class="hero-title">🚦 Traffic AI Platform</div>
    <p class="hero-sub">
        Computer vision workspace for YOLOv8 vehicle tracking and line counting,
        rule-based license plate OCR, and color/shape traffic sign detection.
    </p>
</div>
""", unsafe_allow_html=True)

# Gather real workspace status
outputs_dir = project_root / "outputs"
model_path = project_root / "ml_models" / "yolov8n.pt"
processed_videos = len(list(outputs_dir.glob("*.mp4"))) if outputs_dir.exists() else 0
processed_csvs = len(list(outputs_dir.glob("*.csv"))) if outputs_dir.exists() else 0
if model_path.exists() and model_path.stat().st_size > 0:
    model_status = f"Ready ({model_path.stat().st_size / (1024 * 1024):.1f} MB)"
else:
    model_status = "Missing"

try:
    import torch
    compute_device = "CUDA GPU" if torch.cuda.is_available() else "CPU"
except Exception:
    compute_device = "Unknown"

# Live system status row
st.markdown('<div class="section-label">System Status</div>', unsafe_allow_html=True)
s1, s2, s3, s4 = st.columns(4)
for col, label, value in [
    (s1, "Processed Videos (outputs/)", str(processed_videos)),
    (s2, "CSV Reports (outputs/)", str(processed_csvs)),
    (s3, "YOLOv8n Weights", model_status),
    (s4, "Compute Device", compute_device),
]:
    with col:
        st.markdown(
            f'<div class="status-tile"><div class="status-label">{label}</div>'
            f'<div class="status-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

# Active modules
st.markdown('<div class="section-label">Active Modules</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3, gap="medium")

with c1:
    st.markdown("""
    <div class="module-card">
        <span class="badge badge-ok">Working</span>
        <div class="module-title">🚗 Vehicle Analytics</div>
        <p class="module-desc">
            YOLOv8n detection &amp; BoT-SORT tracking, line-crossing counts,
            uncalibrated speed estimates, live preview, H.264 output, and CSV exports.
        </p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Open Vehicle Analytics", type="primary", use_container_width=True):
        st.switch_page("pages/1_Vehicle_Analytics.py")

with c2:
    st.markdown("""
    <div class="module-card">
        <span class="badge badge-exp">Experimental</span>
        <div class="module-title">🔢 ANPR System</div>
        <p class="module-desc">
            Multi-color &amp; edge plate candidate finder with EasyOCR,
            position-aware digit fixes, blacklist alerts, and image/video CSV export.
        </p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Open ANPR System", use_container_width=True):
        st.switch_page("pages/2_ANPR.py")

with c3:
    st.markdown("""
    <div class="module-card">
        <span class="badge badge-exp">Experimental</span>
        <div class="module-title">🛑 Traffic Signs</div>
        <p class="module-desc">
            HSV color &amp; contour shape detector for stop, yield, warning,
            and unclassified red-circle signs on images or sampled video frames.
        </p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Open Traffic Signs", use_container_width=True):
        st.switch_page("pages/3_Traffic_Signs.py")

# Planned modules
st.markdown('<div class="section-label">Planned Modules</div>', unsafe_allow_html=True)
p1, p2, p3 = st.columns(3, gap="medium")

with p1:
    st.markdown("""
    <div class="module-card muted">
        <span class="badge badge-soon">Coming Soon</span>
        <div class="module-title">🅿️ Parking Monitor</div>
        <p class="module-desc">
            Spot occupancy detection and duration tracking (placeholder page only).
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("Coming Soon", key="btn_parking", use_container_width=True, disabled=True)

with p2:
    st.markdown("""
    <div class="module-card muted">
        <span class="badge badge-soon">Coming Soon</span>
        <div class="module-title">🚨 Violations</div>
        <p class="module-desc">
            Red-light and stop-sign violation capture (placeholder page only).
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("Coming Soon", key="btn_violations", use_container_width=True, disabled=True)

with p3:
    st.markdown("""
    <div class="module-card muted">
        <span class="badge badge-soon">Coming Soon</span>
        <div class="module-title">📊 Analytics Dashboard</div>
        <p class="module-desc">
            Historical trends and summary charts (placeholder page only).
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("Coming Soon", key="btn_analytics", use_container_width=True, disabled=True)

st.markdown("---")

info1, info2 = st.columns(2)
with info1:
    with st.expander("📖 Quick Start"):
        st.markdown("""
        1. Open **Vehicle Analytics**, upload a video (MP4/AVI/MOV/MKV), and adjust line coordinates to match your resolution.
        2. Use **Process every Nth frame** (`2` or higher) on CPU for faster runs while watching the live preview.
        3. For **ANPR** and **Traffic Signs**, upload clear close-up images or scan sampled video frames and export results as CSV.
        """)

with info2:
    with st.expander("ℹ️ Stack & Known Limitations"):
        st.markdown("""
        - **Detection & Tracking:** Ultralytics YOLOv8n (`ml_models/yolov8n.pt`) + BoT-SORT (`lapx`)
        - **OCR:** EasyOCR on CPU (`Pillow<10`); PaddleOCR and Tesseract backends are optional
        - **Limitations:** Speed values are uncalibrated estimates (no perspective homography); ANPR and sign detection use color/edge heuristics; speed limit number reading is not implemented.
        """)

st.markdown('<div class="footer-note">Traffic AI Platform • Python &amp; Streamlit</div>', unsafe_allow_html=True)

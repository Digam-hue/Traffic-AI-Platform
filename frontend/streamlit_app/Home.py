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

# Smooth, recruiter-ready single-file HTML/CSS theme (airy slate-light palette, no stark black)
st.markdown("""
<style>
    /* Global airy canvas */
    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.12), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.10), transparent 36%),
            linear-gradient(180deg, #f6f8fc 0%, #eef2f7 100%);
        color: #0f172a;
    }

    /* Soft sidebar instead of harsh dark */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid rgba(15, 23, 42, 0.08);
    }
    section[data-testid="stSidebar"] * {
        color: #1e293b;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
        background: #f1f5f9;
        border-radius: 10px;
    }

    /* Top header bar transparent */
    header[data-testid="stHeader"] {
        background: rgba(246, 248, 252, 0.72);
        backdrop-filter: blur(8px);
    }

    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2.4rem;
        max-width: 1180px;
    }

    /* Hero banner */
    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.3rem 2.5rem;
        border-radius: 20px;
        background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 52%, #0891b2 100%);
        color: #ffffff;
        box-shadow: 0 18px 40px rgba(30, 58, 95, 0.18);
        margin-bottom: 1.9rem;
    }
    .hero-eyebrow {
        display: inline-block;
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.10em;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.26);
        color: #e0f2fe;
        margin-bottom: 0.85rem;
    }
    .hero-title {
        font-size: 2.45rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0 0 0.5rem 0;
        line-height: 1.12;
        color: #ffffff;
    }
    .hero-sub {
        font-size: 1.03rem;
        line-height: 1.55;
        color: rgba(241, 245, 249, 0.92);
        margin: 0 0 1.2rem 0;
        max-width: 700px;
    }
    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
    }
    .tech-pill {
        font-size: 0.76rem;
        font-weight: 600;
        padding: 0.26rem 0.68rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.24);
        color: #f8fafc;
    }

    /* Section headings */
    .section-label {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.10em;
        color: #475569;
        margin: 1.4rem 0 0.75rem 0;
    }

    /* Status tiles */
    .status-tile {
        background: #ffffff;
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-top: 3px solid #2563eb;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.045);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .status-tile.teal { border-top-color: #0891b2; }
    .status-tile.emerald { border-top-color: #059669; }
    .status-tile.indigo { border-top-color: #4f46e5; }
    .status-tile:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 26px rgba(15, 23, 42, 0.08);
    }
    .status-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748b;
        margin-bottom: 0.3rem;
    }
    .status-value {
        font-size: 1.42rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #0f172a;
        margin: 0;
    }

    /* Module cards */
    .module-card {
        background: #ffffff;
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 16px;
        padding: 1.35rem 1.35rem 1.15rem 1.35rem;
        box-shadow: 0 6px 22px rgba(15, 23, 42, 0.05);
        min-height: 185px;
        margin-bottom: 0.65rem;
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1),
                    box-shadow 0.22s ease,
                    border-color 0.22s ease;
    }
    .module-card:hover {
        transform: translateY(-3px);
        border-color: rgba(37, 99, 235, 0.35);
        box-shadow: 0 14px 32px rgba(37, 99, 235, 0.11);
    }
    .module-card.muted {
        background: #f8fafc;
        box-shadow: none;
        border-style: dashed;
        border-color: rgba(100, 116, 139, 0.28);
    }
    .module-card.muted:hover {
        transform: none;
        border-color: rgba(100, 116, 139, 0.28);
        box-shadow: none;
    }
    .module-title {
        font-size: 1.16rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0.55rem 0 0.45rem 0;
        letter-spacing: -0.01em;
    }
    .module-desc {
        font-size: 0.90rem;
        color: #475569;
        line-height: 1.52;
        margin: 0;
    }

    /* Status badges */
    .badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.20rem 0.62rem;
        border-radius: 999px;
        letter-spacing: 0.02em;
    }
    .badge-ok {
        background: #ecfdf5;
        color: #047857;
        border: 1px solid #a7f3d0;
    }
    .badge-exp {
        background: #fffbeb;
        color: #b45309;
        border: 1px solid #fde68a;
    }
    .badge-soon {
        background: #f1f5f9;
        color: #475569;
        border: 1px solid #cbd5e1;
    }

    /* Smooth buttons */
    div.stButton > button {
        border-radius: 11px;
        font-weight: 600;
        padding: 0.52rem 1rem;
        background: #ffffff;
        color: #0f172a;
        border: 1px solid rgba(15, 23, 42, 0.14);
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        transition: all 0.18s ease;
    }
    div.stButton > button:hover:not(:disabled) {
        border-color: #2563eb;
        color: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(37, 99, 235, 0.14);
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb 0%, #0891b2 100%);
        color: #ffffff;
        border: none;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.24);
    }
    div.stButton > button[kind="primary"]:hover:not(:disabled) {
        color: #ffffff;
        box-shadow: 0 10px 22px rgba(37, 99, 235, 0.30);
    }
    div.stButton > button:disabled {
        background: #f1f5f9;
        color: #94a3b8;
        border-color: #e2e8f0;
        box-shadow: none;
    }

    /* Info expanders */
    div[data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.035);
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] p,
    div[data-testid="stExpander"] li {
        color: #334155 !important;
    }
    div[data-testid="stExpander"] summary {
        font-weight: 600;
        color: #0f172a !important;
    }

    hr {
        border-color: rgba(15, 23, 42, 0.08) !important;
    }

    .footer-note {
        text-align: center;
        font-size: 0.84rem;
        color: #64748b;
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Hero header
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Computer Vision Portfolio</div>
    <div class="hero-title">Traffic AI Platform</div>
    <p class="hero-sub">
        A unified Python and Streamlit workspace for YOLOv8 vehicle detection &amp; line counting,
        rule-based license plate OCR, and color/shape traffic sign detection.
    </p>
    <div class="pill-row">
        <span class="tech-pill">Python 3.10</span>
        <span class="tech-pill">YOLOv8n</span>
        <span class="tech-pill">BoT-SORT</span>
        <span class="tech-pill">OpenCV</span>
        <span class="tech-pill">EasyOCR</span>
        <span class="tech-pill">FFmpeg H.264</span>
        <span class="tech-pill">Streamlit</span>
    </div>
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
s1, s2, s3, s4 = st.columns(4, gap="medium")
for col, cls, label, value in [
    (s1, "", "Processed Videos (outputs/)", str(processed_videos)),
    (s2, "teal", "CSV Reports (outputs/)", str(processed_csvs)),
    (s3, "emerald", "YOLOv8n Weights", model_status),
    (s4, "indigo", "Compute Device", compute_device),
]:
    with col:
        st.markdown(
            f'<div class="status-tile {cls}"><div class="status-label">{label}</div>'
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
            YOLOv8n detection &amp; BoT-SORT tracking, 1-way / 2-way line counting,
            live frame preview, H.264 playback, speed estimates, and CSV exports.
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
            Multi-color &amp; edge plate candidate detection with EasyOCR,
            position-aware digit fixes, blacklist alerts, and CSV downloads.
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

info1, info2 = st.columns(2, gap="medium")
with info1:
    with st.expander("📖 Quick Start"):
        st.markdown("""
        1. Open **Vehicle Analytics**, upload a video (MP4/AVI/MOV/MKV), and adjust line coordinates to match your resolution.
        2. Set **Process every Nth frame** (`2` or higher) on CPU for faster processing while watching the live detection preview.
        3. For **ANPR** and **Traffic Signs**, upload clear close-up images or scan sampled video frames and download detections as CSV.
        """)

with info2:
    with st.expander("ℹ️ Stack & Known Limitations"):
        st.markdown("""
        - **Detection & Tracking:** Ultralytics YOLOv8n (`ml_models/yolov8n.pt`, AGPL-3.0) + BoT-SORT (`lapx`)
        - **OCR:** EasyOCR on CPU (`Pillow<10`); PaddleOCR and Tesseract backends are optional
        - **Limitations:** Speed values are uncalibrated estimates (no perspective homography); ANPR and sign detection use color/edge heuristics; speed limit number reading is not implemented.
        """)

st.markdown('<div class="footer-note">Traffic AI Platform • Built with Python, OpenCV, YOLOv8 &amp; Streamlit</div>', unsafe_allow_html=True)

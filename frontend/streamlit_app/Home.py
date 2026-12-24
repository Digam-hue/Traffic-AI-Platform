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
    /* Global light blue-grey canvas */
    .stApp {
        background: #F1F5F9;
        color: #0F172A;
    }

    /* Clean white sidebar with blue active item */
    section[data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid rgba(15, 23, 42, 0.08);
    }
    section[data-testid="stSidebar"] * {
        color: #0F172A;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
        border-radius: 10px;
        margin: 2px 6px;
        transition: background 0.16s ease, color 0.16s ease;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
        background: #EFF6FF;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
        background: #EFF6FF;
        border-left: 3px solid #2563EB;
        font-weight: 700;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] span {
        color: #2563EB !important;
    }

    /* Top header bar */
    header[data-testid="stHeader"] {
        background: rgba(241, 245, 249, 0.82);
        backdrop-filter: blur(8px);
    }

    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2.4rem;
        max-width: 1180px;
    }

    /* Hero banner: Deep Navy -> Electric Blue -> Cyan */
    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.3rem 2.5rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #123B70 0%, #2563EB 58%, #06B6D4 100%);
        color: #FFFFFF;
        box-shadow: 0 14px 34px rgba(18, 59, 112, 0.18);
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
        background: #FFFFFF;
        border: 1px solid rgba(15, 23, 42, 0.07);
        border-top: 3px solid #2563EB;
        border-radius: 16px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .status-tile.cyan { border-top-color: #06B6D4; }
    .status-tile.navy { border-top-color: #123B70; }
    .status-tile.indigo { border-top-color: #6366F1; }
    .status-tile:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
    }
    .status-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748B;
        margin-bottom: 0.3rem;
    }
    .status-value {
        font-size: 1.42rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #0F172A;
        margin: 0;
    }

    /* Module cards (consistent 16px radius & subtle shadow) */
    .module-card {
        background: #FFFFFF;
        border: 1px solid rgba(15, 23, 42, 0.07);
        border-top: 4px solid var(--accent, #2563EB);
        border-radius: 16px;
        padding: 1.35rem 1.35rem 1.15rem 1.35rem;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05);
        min-height: 185px;
        margin-bottom: 0.65rem;
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1),
                    box-shadow 0.22s ease,
                    border-color 0.22s ease;
    }
    .module-card:hover {
        transform: translateY(-3px);
        border-color: var(--accent, #2563EB);
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.09);
    }
    .module-card.muted {
        background: #FFFFFF;
        opacity: 0.88;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }
    .module-card.muted:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.07);
    }
    .mod-vehicle { --accent: #2563EB; }
    .mod-anpr    { --accent: #8B5CF6; }
    .mod-signs   { --accent: #F59E0B; }
    .mod-parking { --accent: #06B6D4; }
    .mod-viol    { --accent: #EF4444; }
    .mod-dash    { --accent: #6366F1; }

    .module-title {
        font-size: 1.16rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0.55rem 0 0.45rem 0;
        letter-spacing: -0.01em;
    }
    .module-desc {
        font-size: 0.90rem;
        color: #475569;
        line-height: 1.52;
        margin: 0;
    }

    /* Semantic module badges */
    .badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.20rem 0.62rem;
        border-radius: 999px;
        letter-spacing: 0.02em;
    }
    .badge-vehicle { background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }
    .badge-anpr    { background: #F5F3FF; color: #6D28D9; border: 1px solid #DDD6FE; }
    .badge-signs   { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }
    .badge-parking { background: #ECFEFF; color: #0E7490; border: 1px solid #A5F3FC; }
    .badge-viol    { background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; }
    .badge-dash    { background: #EEF2FF; color: #4338CA; border: 1px solid #C7D2FE; }

    /* Smooth buttons */
    div.stButton > button {
        border-radius: 12px;
        font-weight: 600;
        padding: 0.52rem 1rem;
        background: #FFFFFF;
        color: #0F172A;
        border: 1px solid rgba(15, 23, 42, 0.12);
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        transition: all 0.18s ease;
    }
    div.stButton > button:hover:not(:disabled) {
        border-color: #2563EB;
        color: #2563EB;
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(37, 99, 235, 0.12);
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #123B70 0%, #2563EB 100%);
        color: #FFFFFF;
        border: none;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.24);
    }
    div.stButton > button[kind="primary"]:hover:not(:disabled) {
        color: #FFFFFF;
        box-shadow: 0 10px 22px rgba(37, 99, 235, 0.30);
    }
    div.stButton > button:disabled {
        background: #E2E8F0;
        color: #64748B;
        border-color: #CBD5E1;
        box-shadow: none;
    }

    /* Info expanders */
    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid rgba(15, 23, 42, 0.07);
        border-radius: 16px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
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
    (s2, "cyan", "CSV Reports (outputs/)", str(processed_csvs)),
    (s3, "navy", "YOLOv8n Weights", model_status),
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
    <div class="module-card mod-vehicle">
        <span class="badge badge-vehicle">Working</span>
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
    <div class="module-card mod-anpr">
        <span class="badge badge-anpr">Experimental</span>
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
    <div class="module-card mod-signs">
        <span class="badge badge-signs">Experimental</span>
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
    <div class="module-card muted mod-parking">
        <span class="badge badge-parking">Coming Soon</span>
        <div class="module-title">🅿️ Parking Monitor</div>
        <p class="module-desc">
            Spot occupancy detection and duration tracking (placeholder page only).
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("Coming Soon", key="btn_parking", use_container_width=True, disabled=True)

with p2:
    st.markdown("""
    <div class="module-card muted mod-viol">
        <span class="badge badge-viol">Coming Soon</span>
        <div class="module-title">⚠️ Violations</div>
        <p class="module-desc">
            Red-light and stop-sign violation capture (placeholder page only).
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("Coming Soon", key="btn_violations", use_container_width=True, disabled=True)

with p3:
    st.markdown("""
    <div class="module-card muted mod-dash">
        <span class="badge badge-dash">Coming Soon</span>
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

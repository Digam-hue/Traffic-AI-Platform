"""
Traffic AI Platform - Main Dashboard
Unified interface for all traffic analysis modules
"""
import streamlit as st
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Page configuration
st.set_page_config(
    page_title="Traffic AI Platform",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .stat-box {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 5px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<div class="main-header">🚦 Traffic AI Platform</div>', unsafe_allow_html=True)

st.markdown("""
<div style="text-align: center; font-size: 1.2rem; color: #666; margin-bottom: 3rem;">
    Enterprise-Grade Computer Vision System for Traffic Management
</div>
""", unsafe_allow_html=True)

# Feature overview
st.header("🎯 Available Modules")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    ### 🚗 Vehicle Analytics
    - Real-time vehicle counting
    - Speed estimation & enforcement
    - Multi-lane tracking
    - Vehicle classification
    - Violation detection
    """)
    if st.button("Launch Vehicle Analytics", use_container_width=True):
        st.switch_page("pages/1_Vehicle_Analytics.py")

with col2:
    st.markdown("""
    ### 🔢 ANPR System
    - License plate detection
    - OCR text recognition
    - Blacklist/whitelist checking
    - Stolen vehicle alerts
    - Access control integration
    """)
    if st.button("Launch ANPR System", use_container_width=True):
        st.switch_page("pages/2_ANPR.py")

with col3:
    st.markdown("""
    ### 🚦 Traffic Signs
    - Sign detection & classification
    - Speed limit recognition
    - Warning sign identification
    - Auto speed limit updates
    - Compliance monitoring
    """)
    if st.button("Launch Sign Detection", use_container_width=True):
        st.switch_page("pages/3_Traffic_Signs.py")

st.markdown("---")

col4, col5, col6 = st.columns(3)

with col4:
    st.markdown("""
    ### 🅿️ Parking Monitor
    - Spot occupancy tracking
    - Duration monitoring
    - Overstay detection
    - Revenue analytics
    - Availability heatmaps
    """)
    if st.button("Launch Parking Monitor", use_container_width=True, disabled=True):
        st.info("Coming Soon!")

with col5:
    st.markdown("""
    ### 🚨 Violations
    - Red light running
    - Stop sign violations
    - Wrong-way detection
    - Evidence capture
    - Report generation
    """)
    if st.button("Launch Violation System", use_container_width=True, disabled=True):
        st.info("Coming Soon!")

with col6:
    st.markdown("""
    ### 📊 Analytics Dashboard
    - Historical trends
    - Traffic flow analysis
    - Peak hour detection
    - Predictive insights
    - Export reports
    """)
    if st.button("Launch Analytics", use_container_width=True, disabled=True):
        st.info("Coming Soon!")

st.markdown("---")

# Quick stats (real status from workspace)
st.header("📈 System Status")

project_root = Path(__file__).resolve().parents[2]
outputs_dir = project_root / "outputs"
model_path = project_root / "ml_models" / "yolov8n.pt"
processed_videos = len(list(outputs_dir.glob("*.mp4"))) if outputs_dir.exists() else 0
processed_csvs = len(list(outputs_dir.glob("*.csv"))) if outputs_dir.exists() else 0
try:
    import torch
    compute_device = "CUDA GPU" if torch.cuda.is_available() else "CPU"
except Exception:
    compute_device = "Unknown"

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

with metric_col1:
    st.metric("Processed Videos (outputs/)", str(processed_videos))

with metric_col2:
    st.metric("CSV Reports (outputs/)", str(processed_csvs))

with metric_col3:
    if model_path.exists() and model_path.stat().st_size > 0:
        size_mb = model_path.stat().st_size / (1024 * 1024)
        st.metric("YOLOv8n Weights", f"Ready ({size_mb:.1f} MB)")
    else:
        st.metric("YOLOv8n Weights", "Missing")

with metric_col4:
    st.metric("Compute Device", compute_device)

st.markdown("---")

# Getting started guide
with st.expander("📖 Getting Started Guide"):
    st.markdown("""
    ## How to Use This Platform
    
    ### 1. Choose Your Module
    Select the appropriate module from the buttons above based on your task:
    - **Vehicle Analytics**: Count vehicles, measure speeds, detect violations
    - **ANPR**: Recognize license plates for access control or enforcement
    - **Traffic Signs**: Detect and classify road signs
    
    ### 2. Upload Your Video
    Each module accepts video files in formats:
    - MP4, MOV, AVI
    - Recommended: 1080p @ 30fps
    - Maximum file size: 500MB
    
    ### 3. Configure Settings
    Adjust parameters in the sidebar:
    - **Confidence**: Detection sensitivity (0.1 - 1.0)
    - **Speed Calibration**: Pixels per meter for your camera angle
    - **ROI Mask**: Optional region of interest
    
    ### 4. Process & Download
    - Click "Start Processing"
    - Monitor progress bar
    - Download processed video and reports
    
    ### 5. Review Results
    - Watch annotated video
    - Check CSV reports
    - Analyze violations
    
    ---
    
    ## System Requirements
    - **CPU**: Multi-core recommended for real-time processing
    - **RAM**: 8GB minimum, 16GB recommended
    - **GPU**: Optional but significantly improves performance
    - **Storage**: Depends on video sizes
    
    ---
    
    ## Tips for Best Results
    1. **Camera Placement**: Mount camera at 30-45° angle, 4-6 meters high
    2. **Lighting**: Ensure good lighting for ANPR
    3. **Resolution**: Higher resolution = better plate recognition
    4. **Calibration**: Accurately measure your pixels-per-meter for speed estimation
    5. **Masking**: Use ROI masks to exclude irrelevant areas
    """)

# About section
with st.expander("ℹ️ About This Platform"):
    st.markdown("""
    ## Traffic AI Platform v1.0
    
    A comprehensive computer vision system for intelligent traffic management.
    Built with state-of-the-art deep learning models.
    
    ### Key Technologies
    - **Detection**: YOLOv8 (Real-time object detection)
    - **Tracking**: DeepSORT (Multi-object tracking)
    - **OCR**: EasyOCR / PaddleOCR (License plate recognition)
    - **Classification**: Custom CNN models
    
    ### Use Cases
    - Smart city traffic management
    - Highway toll collection
    - Parking automation
    - Speed enforcement
    - Access control
    - Security surveillance
    
    ### Support
    For issues or feature requests, please contact support.
    
    ---
    
    **Developed with ❤️ using Streamlit, OpenCV, and PyTorch**
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    Traffic AI Platform © 2026 | Enterprise Computer Vision Solutions
</div>
""", unsafe_allow_html=True)

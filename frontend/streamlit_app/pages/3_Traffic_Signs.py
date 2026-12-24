"""Traffic Sign Detection - Streamlit Page"""
import streamlit as st
import cv2
import numpy as np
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
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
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
                        
                        if not signs:
                            st.info("No signs detected. Try adjusting confidence.")
                        
                        # Show summary
                        summary = detector.export_summary(signs)
                        st.json(summary)
                
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.info("Video processing is not enabled on this page yet. Please upload an image.")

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

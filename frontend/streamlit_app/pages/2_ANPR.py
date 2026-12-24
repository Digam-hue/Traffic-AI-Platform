"""ANPR Module - Streamlit Page"""
import streamlit as st
import cv2
import numpy as np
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
            # Read image
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            if st.button("🔍 Detect Plates"):
                with st.spinner("Processing..."):
                    try:
                        # Initialize detector
                        detector = PlateDetector(ocr_backend=ocr_backend, confidence=confidence)
                        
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
                            
                            if not results:
                                st.info("No plates detected. Try adjusting confidence threshold.")
                    
                    except Exception as e:
                        st.error(f"Error: {e}")
                        st.info("Make sure the required OCR backend is installed.")
        else:
            st.info("Video processing is not enabled on this page yet. Please upload an image.")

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

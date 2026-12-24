"""
ANPR (Automatic Number Plate Recognition) Module
Detects and reads license plates from vehicle images
"""
import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import re
import logging

logger = logging.getLogger(__name__)


def _use_gpu() -> bool:
    """Return True only when CUDA is available."""
    try:
        import torch
        return bool(torch.cuda.is_available())
    except Exception:
        return False


class PlateDetector:
    """
    License plate detection and OCR
    Supports multiple detection methods and OCR backends
    """
    
    def __init__(self, ocr_backend: str = "easyocr", confidence: float = 0.5):
        """
        Initialize plate detector
        
        Args:
            ocr_backend: OCR engine to use ('easyocr', 'paddleocr', or 'tesseract')
            confidence: Minimum confidence threshold
        """
        self.ocr_backend = ocr_backend
        self.confidence = confidence
        self.ocr_reader = None
        
        # Initialize OCR engine
        self._init_ocr()
        
        # Plate pattern regex (customize for your region)
        # Example: Indian plates (State code + numbers + letters)
        self.plate_patterns = [
            r'[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,2}\s?\d{1,4}',  # Indian
            r'[A-Z]{3}\s?\d{3,4}',  # Simple format
            r'\d{1,3}\s?[A-Z]{1,3}\s?\d{1,4}'  # Alternative
        ]
        
        # Blacklist/watchlist management
        self.blacklist: set = set()
        self.whitelist: set = set()
        
        logger.info(f"ANPR initialized with {ocr_backend} backend")
    
    def _init_ocr(self):
        """Initialize OCR engine"""
        try:
            if self.ocr_backend == "easyocr":
                import easyocr
                from pathlib import Path
                import os
                gpu_available = _use_gpu()
                easyocr_kwargs = {'gpu': gpu_available}
                default_home_dir = Path.home() / ".EasyOCR"
                if not default_home_dir.exists() and not os.access(Path.home(), os.W_OK):
                    fallback_dir = Path(__file__).resolve().parents[3] / "temp" / "easyocr"
                    model_dir = fallback_dir / "model"
                    user_net_dir = fallback_dir / "user_network"
                    model_dir.mkdir(parents=True, exist_ok=True)
                    user_net_dir.mkdir(parents=True, exist_ok=True)
                    easyocr_kwargs['model_storage_directory'] = str(model_dir)
                    easyocr_kwargs['user_network_directory'] = str(user_net_dir)
                self.ocr_reader = easyocr.Reader(['en'], **easyocr_kwargs)
                logger.info(f"EasyOCR initialized (gpu={gpu_available})")
            
            elif self.ocr_backend == "paddleocr":
                from paddleocr import PaddleOCR
                gpu_available = _use_gpu()
                self.ocr_reader = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=gpu_available)
                logger.info(f"PaddleOCR initialized (use_gpu={gpu_available})")
            
            elif self.ocr_backend == "tesseract":
                import pytesseract
                # Tesseract doesn't need initialization
                self.ocr_reader = pytesseract
                logger.info("Tesseract OCR selected")
            
            else:
                raise ValueError(f"Unknown OCR backend: {self.ocr_backend}")
        
        except ImportError as e:
            logger.error(f"OCR backend not available: {e}")
            logger.info("Install with: pip install easyocr or paddleocr")
            raise
    
    def detect_plate_region(self, image: np.ndarray) -> List[Dict]:
        """
        Detect license plate regions in image
        Uses multiple methods for robustness
        
        Args:
            image: Input image (BGR)
        
        Returns:
            List of detected plate regions with bounding boxes
        """
        plates = []
        
        # Method 1: Color-based detection (yellow/white plates)
        color_plates = self._detect_by_color(image)
        plates.extend(color_plates)
        
        # Method 2: Edge-based detection
        edge_plates = self._detect_by_edges(image)
        plates.extend(edge_plates)
        
        # Method 3: ML-based detection (if model available)
        # ml_plates = self._detect_by_ml(image)
        # plates.extend(ml_plates)
        
        # Remove duplicates (plates detected by multiple methods)
        plates = self._remove_duplicate_plates(plates)
        
        return plates
    
    def _detect_by_color(self, image: np.ndarray) -> List[Dict]:
        """Detect plates using color segmentation"""
        plates = []
        
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Yellow plate range (common in India)
        yellow_lower = np.array([15, 100, 100])
        yellow_upper = np.array([35, 255, 255])
        yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
        
        # White plate range
        white_lower = np.array([0, 0, 200])
        white_upper = np.array([180, 30, 255])
        white_mask = cv2.inRange(hsv, white_lower, white_upper)
        
        # Combine masks
        mask = cv2.bitwise_or(yellow_mask, white_mask)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Filter by area (plates are typically 3000-30000 pixels)
            if 3000 < area < 30000:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / float(h)
                
                # Plates typically have aspect ratio between 2:1 and 5:1
                if 2.0 < aspect_ratio < 5.0:
                    plates.append({
                        'bbox': [x, y, x+w, y+h],
                        'method': 'color',
                        'confidence': 0.7
                    })
        
        return plates
    
    def _detect_by_edges(self, image: np.ndarray) -> List[Dict]:
        """Detect plates using edge detection"""
        plates = []
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to reduce noise while keeping edges
        filtered = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # Detect edges
        edges = cv2.Canny(filtered, 30, 200)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        # Sort by area, largest first
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:30]
        
        for contour in contours:
            # Approximate contour to polygon
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
            
            # Look for rectangular shapes (4 corners)
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                aspect_ratio = w / float(h)
                
                # Check aspect ratio
                if 2.0 < aspect_ratio < 5.0:
                    area = w * h
                    if 3000 < area < 30000:
                        plates.append({
                            'bbox': [x, y, x+w, y+h],
                            'method': 'edge',
                            'confidence': 0.6
                        })
        
        return plates
    
    def _remove_duplicate_plates(self, plates: List[Dict]) -> List[Dict]:
        """Remove overlapping plate detections"""
        if not plates:
            return []
        
        # Sort by confidence
        plates = sorted(plates, key=lambda x: x['confidence'], reverse=True)
        
        final_plates = []
        for plate in plates:
            # Check if this plate overlaps with any already selected
            is_duplicate = False
            for final_plate in final_plates:
                if self._iou(plate['bbox'], final_plate['bbox']) > 0.5:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                final_plates.append(plate)
        
        return final_plates
    
    def _iou(self, box1: List, box2: List) -> float:
        """Calculate Intersection over Union"""
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        
        box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
        box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
        
        union = box1_area + box2_area - intersection
        
        return intersection / union if union > 0 else 0
    
    def read_plate_text(self, image: np.ndarray, bbox: List) -> Optional[Dict]:
        """
        Extract text from detected plate region
        
        Args:
            image: Full image
            bbox: Plate bounding box [x1, y1, x2, y2]
        
        Returns:
            Dictionary with plate text and confidence
        """
        # Extract plate region
        x1, y1, x2, y2 = map(int, bbox)
        plate_img = image[y1:y2, x1:x2]
        
        if plate_img.size == 0:
            return None
        
        # Preprocess plate image
        plate_img = self._preprocess_plate(plate_img)
        
        # OCR based on backend
        try:
            if self.ocr_backend == "easyocr":
                results = self.ocr_reader.readtext(plate_img)
                if results:
                    text = " ".join([res[1] for res in results])
                    conf = np.mean([res[2] for res in results])
                else:
                    return None
            
            elif self.ocr_backend == "paddleocr":
                results = self.ocr_reader.ocr(plate_img, cls=True)
                if results and results[0]:
                    text = " ".join([res[1][0] for res in results[0]])
                    conf = np.mean([res[1][1] for res in results[0]])
                else:
                    return None
            
            elif self.ocr_backend == "tesseract":
                import pytesseract
                text = pytesseract.image_to_string(plate_img, config='--psm 7')
                conf = 0.7  # Tesseract doesn't provide confidence easily
            
            # Clean and validate text
            text = self._clean_plate_text(text)
            
            if text and conf >= self.confidence:
                return {
                    'text': text,
                    'confidence': float(conf),
                    'bbox': bbox
                }
        
        except Exception as e:
            logger.warning(f"OCR error ({self.ocr_backend}): {e}")
        
        return None
    
    def _preprocess_plate(self, plate_img: np.ndarray) -> np.ndarray:
        """
        Preprocess plate image for better OCR
        
        Args:
            plate_img: Plate region image
        
        Returns:
            Preprocessed image
        """
        # Resize for better OCR (height ~= 100 pixels)
        height, width = plate_img.shape[:2]
        if height < 100:
            scale = 100 / height
            new_width = int(width * scale)
            plate_img = cv2.resize(plate_img, (new_width, 100))
        
        # Convert to grayscale
        if len(plate_img.shape) == 3:
            gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
        else:
            gray = plate_img
        
        # Apply adaptive thresholding
        binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                       cv2.THRESH_BINARY, 11, 2)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(binary)
        
        return denoised
    
    def _fix_digits_in_positions(self, text: str) -> str:
        """
        Convert common OCR lookalikes (O->0, I->1, S->5) ONLY at positions
        where a matching plate format expects a digit.
        """
        digit_map = {'O': '0', 'I': '1', 'S': '5'}
        d_char = r'[0-9OIS]'
        # Ordered from most specific to simplest format.
        # Each tuple is (segment_pattern, is_digit_slot)
        formats = [
            # Indian: AA DD AA DDDD (e.g. DL 01 AB 1234)
            [('[A-Z]{2}', False), (f'{d_char}{{1,2}}', True), ('[A-Z]{1,2}', False), (f'{d_char}{{1,4}}', True)],
            # Simple: AAA DDDD (e.g. ABC 1234)
            [('[A-Z]{3}', False), (f'{d_char}{{3,4}}', True)],
            # Alternative: DDD AAA DDDD
            [(f'{d_char}{{1,3}}', True), ('[A-Z]{1,3}', False), (f'{d_char}{{1,4}}', True)],
        ]

        for fmt in formats:
            # Build anchored regex with capturing groups separated by optional whitespace
            regex = r'^(' + r')\s*('.join(part for part, _ in fmt) + r')$'
            match = re.match(regex, text)
            if match:
                fixed_parts = []
                for idx, (_, is_digit) in enumerate(fmt, start=1):
                    part = match.group(idx)
                    if is_digit:
                        part = ''.join(digit_map.get(ch, ch) for ch in part)
                    fixed_parts.append(part)
                return ''.join(fixed_parts)

        return text

    def _clean_plate_text(self, text: str) -> str:
        """
        Clean and format OCR text
        Removes special characters, fixes OCR errors only in digit positions
        
        Args:
            text: Raw OCR text
        
        Returns:
            Cleaned text
        """
        # Remove special characters except spaces and alphanumeric
        text = re.sub(r'[^A-Z0-9\s]', '', text.upper())
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        # Position-aware OCR digit corrections
        text = self._fix_digits_in_positions(text)
        
        # Validate against patterns
        for pattern in self.plate_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        return text
    
    def process_frame(self, frame: np.ndarray) -> List[Dict]:
        """
        Complete ANPR pipeline for a frame
        
        Args:
            frame: Input frame
        
        Returns:
            List of detected plates with text
        """
        results = []
        
        # Detect plate regions
        plate_regions = self.detect_plate_region(frame)
        
        # Read text from each plate
        for plate in plate_regions:
            plate_text = self.read_plate_text(frame, plate['bbox'])
            
            if plate_text:
                # Check blacklist/whitelist
                status = self._check_plate_status(plate_text['text'])
                
                result = {
                    **plate_text,
                    'status': status,
                    'alert': status == 'BLACKLIST'
                }
                
                results.append(result)
                
                if result['alert']:
                    logger.warning(f"BLACKLIST ALERT: {result['text']}")
        
        return results
    
    def _normalize_plate(self, plate: str) -> str:
        """Uppercase and strip whitespace for consistent matching."""
        return re.sub(r'\s+', '', plate.upper())

    def _check_plate_status(self, plate_text: str) -> str:
        """Check if plate is in blacklist or whitelist"""
        normalized = self._normalize_plate(plate_text)
        if normalized in self.blacklist:
            return 'BLACKLIST'
        elif normalized in self.whitelist:
            return 'WHITELIST'
        else:
            return 'NORMAL'
    
    def add_to_blacklist(self, plate: str):
        """Add plate to blacklist"""
        self.blacklist.add(self._normalize_plate(plate))
        logger.info(f"Added to blacklist: {plate}")
    
    def add_to_whitelist(self, plate: str):
        """Add plate to whitelist"""
        self.whitelist.add(self._normalize_plate(plate))
        logger.info(f"Added to whitelist: {plate}")
    
    def draw_results(self, frame: np.ndarray, results: List[Dict]) -> np.ndarray:
        """
        Draw ANPR results on frame
        
        Args:
            frame: Input frame
            results: List of ANPR results
        
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        for result in results:
            x1, y1, x2, y2 = map(int, result['bbox'])
            text = result['text']
            conf = result['confidence']
            status = result['status']
            
            # Color based on status
            if status == 'BLACKLIST':
                color = (0, 0, 255)  # Red
            elif status == 'WHITELIST':
                color = (0, 255, 0)  # Green
            else:
                color = (255, 165, 0)  # Orange
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw plate text
            label = f"{text} ({conf:.2f})"
            if status != 'NORMAL':
                label += f" [{status}]"
            
            # Background for text
            text_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated, (x1, y1 - text_size[1] - 10), 
                         (x1 + text_size[0], y1), color, -1)
            
            # Draw text
            cv2.putText(annotated, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return annotated

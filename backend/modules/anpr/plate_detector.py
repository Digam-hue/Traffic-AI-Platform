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
        
        # Method 1: Color-based detection (white, yellow, red, green, blue plates)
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
    
    def _area_bounds(self, image: np.ndarray) -> Tuple[int, int]:
        """Scale candidate plate area bounds to image resolution."""
        img_area = image.shape[0] * image.shape[1]
        min_area = max(350, int(img_area * 0.002))
        max_area = max(30000, int(img_area * 0.20))
        return min_area, max_area

    def _detect_by_color(self, image: np.ndarray) -> List[Dict]:
        """Detect plates using color segmentation (white, yellow, red, green, blue)"""
        plates = []
        min_area, max_area = self._area_bounds(image)
        
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        color_masks = {
            # Yellow (commercial)
            'yellow': cv2.inRange(hsv, np.array([15, 90, 90]), np.array([38, 255, 255])),
            # White (private)
            'white': cv2.inRange(hsv, np.array([0, 0, 185]), np.array([180, 40, 255])),
            # Red (temporary/dealer)
            'red': cv2.bitwise_or(
                cv2.inRange(hsv, np.array([0, 90, 70]), np.array([12, 255, 255])),
                cv2.inRange(hsv, np.array([165, 90, 70]), np.array([180, 255, 255])),
            ),
            # Green (EV)
            'green': cv2.inRange(hsv, np.array([38, 70, 50]), np.array([95, 255, 255])),
            # Blue (diplomatic/rental)
            'blue': cv2.inRange(hsv, np.array([98, 90, 70]), np.array([130, 255, 255])),
        }
        
        for color_name, mask in color_masks.items():
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if min_area < area < max_area:
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / float(h) if h > 0 else 0
                    rectangularity = area / float(w * h) if (w * h) > 0 else 0
                    
                    # Plates typically have aspect ratio between 1.6:1 and 5.5:1 (allowing perspective tilt)
                    if 1.6 <= aspect_ratio <= 5.5 and rectangularity >= 0.55:
                        plates.append({
                            'bbox': [x, y, x+w, y+h],
                            'method': f'color_{color_name}',
                            'confidence': 0.7
                        })
        
        return plates
    
    def _detect_by_edges(self, image: np.ndarray) -> List[Dict]:
        """Detect plates using edge detection"""
        plates = []
        min_area, max_area = self._area_bounds(image)
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to reduce noise while keeping edges
        filtered = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # Detect edges
        edges = cv2.Canny(filtered, 30, 200)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        # Sort by area, largest first
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:80]
        
        for contour in contours:
            # Approximate contour to polygon
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.03 * perimeter, True)
            
            # Look for roughly rectangular shapes (4-5 corners for tilted plates)
            if 4 <= len(approx) <= 5:
                x, y, w, h = cv2.boundingRect(approx)
                aspect_ratio = w / float(h) if h > 0 else 0
                
                # Check aspect ratio
                if 1.6 <= aspect_ratio <= 5.5:
                    area = w * h
                    if min_area < area < max_area:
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
        # Extract plate region with a small padding margin
        h_img, w_img = image.shape[:2]
        x1, y1, x2, y2 = map(int, bbox)
        pad = 4
        raw_crop = image[max(0, y1 - pad):min(h_img, y2 + pad), max(0, x1 - pad):min(w_img, x2 + pad)]
        
        if raw_crop.size == 0:
            return None
        
        # Upscale small plate crops so OCR can read characters clearly
        ch, cw = raw_crop.shape[:2]
        if ch < 100:
            scale = 100.0 / ch
            resized_crop = cv2.resize(raw_crop, (max(1, int(cw * scale)), 100), interpolation=cv2.INTER_CUBIC)
        else:
            resized_crop = raw_crop
        
        # OCR based on backend (EasyOCR/PaddleOCR work better on color/gray than hard binary)
        try:
            text = ""
            conf = 0.0
            if self.ocr_backend == "easyocr":
                results = self.ocr_reader.readtext(resized_crop)
                if results:
                    text = " ".join([res[1] for res in results])
                    conf = np.mean([res[2] for res in results])
                else:
                    plate_img = self._preprocess_plate(raw_crop)
                    results = self.ocr_reader.readtext(plate_img)
                    if results:
                        text = " ".join([res[1] for res in results])
                        conf = np.mean([res[2] for res in results])
                    else:
                        return None
            
            elif self.ocr_backend == "paddleocr":
                results = self.ocr_reader.ocr(resized_crop, cls=True)
                if results and results[0]:
                    text = " ".join([res[1][0] for res in results[0]])
                    conf = np.mean([res[1][1] for res in results[0]])
                else:
                    return None
            
            elif self.ocr_backend == "tesseract":
                import pytesseract
                plate_img = self._preprocess_plate(raw_crop)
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
        
        # Remove extra spaces and leading Indian HSRP "IND" badge if present
        text = ' '.join(text.split())
        text = re.sub(r'^IND\s+', '', text)
        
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

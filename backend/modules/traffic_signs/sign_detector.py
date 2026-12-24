"""
Traffic Sign Detection and Classification Module
Detects and classifies traffic signs using color and shape features
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class TrafficSignDetector:
    """
    Detect and classify traffic signs
    Uses color segmentation and shape analysis
    """
    
    def __init__(self, confidence: float = 0.6):
        """
        Initialize sign detector
        
        Args:
            confidence: Minimum confidence threshold
        """
        self.confidence = confidence
        
        # Sign type definitions
        self.sign_types = {
            'speed_limit_20': {'shape': 'circle', 'color': 'red'},
            'speed_limit_30': {'shape': 'circle', 'color': 'red'},
            'speed_limit_40': {'shape': 'circle', 'color': 'red'},
            'speed_limit_50': {'shape': 'circle', 'color': 'red'},
            'speed_limit_60': {'shape': 'circle', 'color': 'red'},
            'speed_limit_80': {'shape': 'circle', 'color': 'red'},
            'speed_limit_100': {'shape': 'circle', 'color': 'red'},
            'stop': {'shape': 'octagon', 'color': 'red'},
            'yield': {'shape': 'triangle', 'color': 'red'},
            'no_entry': {'shape': 'circle', 'color': 'red'},
            'pedestrian': {'shape': 'triangle', 'color': 'blue'},
            'school_zone': {'shape': 'pentagon', 'color': 'yellow'},
            'warning': {'shape': 'triangle', 'color': 'yellow'}
        }
        
        # Current detected speed limits
        self.current_speed_limit = None
        
        logger.info("Traffic sign detector initialized")
    
    def detect_signs(self, image: np.ndarray) -> List[Dict]:
        """
        Detect traffic signs in image
        
        Args:
            image: Input image (BGR)
        
        Returns:
            List of detected signs with classifications
        """
        signs = []
        
        # Detect red circular signs (speed limits, prohibitions)
        red_circles = self._detect_red_circles(image)
        signs.extend(red_circles)
        
        # Detect red octagons (stop signs)
        red_octagons = self._detect_red_octagons(image)
        signs.extend(red_octagons)
        
        # Detect red triangles (yield, warnings)
        red_triangles = self._detect_red_triangles(image)
        signs.extend(red_triangles)
        
        # Detect yellow triangles (warnings)
        yellow_triangles = self._detect_yellow_triangles(image)
        signs.extend(yellow_triangles)
        
        # Classify detected signs
        classified_signs = []
        for sign in signs:
            classification = self._classify_sign(image, sign)
            if classification:
                classified_signs.append(classification)
        
        # Update current speed limit
        self._update_speed_limit(classified_signs)
        
        return classified_signs
    
    def _detect_red_circles(self, image: np.ndarray) -> List[Dict]:
        """Detect red circular signs"""
        return self._detect_colored_shape(image, 'red', 'circle')
    
    def _detect_red_octagons(self, image: np.ndarray) -> List[Dict]:
        """Detect red octagonal signs (stop signs)"""
        return self._detect_colored_shape(image, 'red', 'octagon')
    
    def _detect_red_triangles(self, image: np.ndarray) -> List[Dict]:
        """Detect red triangular signs"""
        return self._detect_colored_shape(image, 'red', 'triangle')
    
    def _detect_yellow_triangles(self, image: np.ndarray) -> List[Dict]:
        """Detect yellow warning signs"""
        return self._detect_colored_shape(image, 'yellow', 'triangle')
    
    def _detect_colored_shape(self, image: np.ndarray, color: str, 
                             shape: str) -> List[Dict]:
        """
        Generic colored shape detector
        
        Args:
            image: Input image
            color: Target color ('red', 'yellow', 'blue')
            shape: Target shape ('circle', 'triangle', 'octagon')
        
        Returns:
            List of detected shapes
        """
        detections = []
        
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Color ranges
        if color == 'red':
            # Red has two ranges in HSV
            lower1 = np.array([0, 120, 70])
            upper1 = np.array([10, 255, 255])
            lower2 = np.array([170, 120, 70])
            upper2 = np.array([180, 255, 255])
            mask = cv2.bitwise_or(cv2.inRange(hsv, lower1, upper1),
                                 cv2.inRange(hsv, lower2, upper2))
        
        elif color == 'yellow':
            lower = np.array([20, 100, 100])
            upper = np.array([30, 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
        
        elif color == 'blue':
            lower = np.array([100, 150, 0])
            upper = np.array([140, 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
        
        else:
            return detections
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Filter by area (signs are typically 2000-50000 pixels)
            if 2000 < area < 50000:
                # Check shape
                if self._is_shape(contour, shape):
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    detections.append({
                        'bbox': [x, y, x+w, y+h],
                        'shape': shape,
                        'color': color,
                        'area': area,
                        'contour': contour
                    })
        
        return detections
    
    def _is_shape(self, contour, target_shape: str) -> bool:
        """
        Check if contour matches target shape
        
        Args:
            contour: OpenCV contour
            target_shape: Target shape name
        
        Returns:
            True if shape matches
        """
        # Approximate contour to polygon
        perimeter = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.04 * perimeter, True)
        vertices = len(approx)
        
        if target_shape == 'circle':
            # Circles have many vertices, check circularity instead
            if perimeter == 0:
                return False
            area = cv2.contourArea(contour)
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            return circularity > 0.7
        
        elif target_shape == 'triangle':
            return vertices == 3
        
        elif target_shape == 'octagon':
            return 7 <= vertices <= 9  # Allow some tolerance
        
        elif target_shape == 'rectangle':
            return vertices == 4
        
        return False
    
    def _classify_sign(self, image: np.ndarray, sign: Dict) -> Optional[Dict]:
        """
        Classify detected sign into specific type
        
        Args:
            image: Full image
            sign: Detected sign dictionary
        
        Returns:
            Classified sign with type and confidence
        """
        shape = sign['shape']
        color = sign['color']
        bbox = sign['bbox']
        
        # Extract sign region
        x1, y1, x2, y2 = map(int, bbox)
        sign_img = image[y1:y2, x1:x2]
        
        if sign_img.size == 0:
            return None
        
        # Classify based on shape and color
        if shape == 'octagon' and color == 'red':
            sign_type = 'stop'
        
        elif shape == 'triangle' and color == 'red':
            sign_type = 'yield'
        
        elif shape == 'triangle' and color == 'yellow':
            sign_type = 'warning'
        
        elif shape == 'circle' and color == 'red':
            # Speed limit OCR is not implemented, so leave red circles unclassified
            speed = self._extract_speed_limit(sign_img)
            if speed:
                sign_type = f'speed_limit_{speed}'
            else:
                sign_type = 'red circle sign (unclassified)'
        
        else:
            sign_type = 'unknown'
        
        return {
            'type': sign_type,
            'bbox': bbox,
            'shape': shape,
            'color': color,
            'confidence': 0.8  # Can be improved with ML classifier
        }
    
    def _extract_speed_limit(self, sign_img: np.ndarray) -> Optional[int]:
        """
        Extract speed limit number from sign image
        Uses template matching or OCR
        
        Args:
            sign_img: Sign region image
        
        Returns:
            Speed limit value or None
        """
        # This is a simplified version
        # In production, use OCR or trained classifier
        
        # Convert to grayscale
        gray = cv2.cvtColor(sign_img, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold to get white numbers on dark background
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Common speed limits to check
        speed_limits = [20, 30, 40, 50, 60, 80, 100]
        
        # In a real implementation, you would:
        # 1. Use template matching with number templates
        # 2. Use OCR (Tesseract/EasyOCR)
        # 3. Use a trained CNN classifier
        
        # For now, return None (requires proper implementation)
        return None
    
    def _update_speed_limit(self, signs: List[Dict]):
        """Update current speed limit based on detected signs"""
        for sign in signs:
            if sign['type'].startswith('speed_limit_'):
                try:
                    limit = int(sign['type'].split('_')[-1])
                    self.current_speed_limit = limit
                    logger.info(f"Speed limit updated to {limit} km/h")
                except ValueError:
                    pass
    
    def get_current_speed_limit(self) -> Optional[int]:
        """Get currently active speed limit"""
        return self.current_speed_limit
    
    def draw_signs(self, frame: np.ndarray, signs: List[Dict]) -> np.ndarray:
        """
        Draw detected signs on frame
        
        Args:
            frame: Input frame
            signs: List of detected signs
        
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        for sign in signs:
            x1, y1, x2, y2 = map(int, sign['bbox'])
            sign_type = sign['type']
            conf = sign['confidence']
            
            # Color based on sign type
            if sign_type == 'stop':
                color = (0, 0, 255)  # Red
            elif sign_type == 'yield':
                color = (0, 165, 255)  # Orange
            elif sign_type.startswith('speed_limit'):
                color = (0, 255, 255)  # Yellow
            elif sign_type == 'warning':
                color = (0, 255, 255)  # Yellow
            else:
                color = (255, 0, 255)  # Magenta
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{sign_type.replace('_', ' ').title()} ({conf:.2f})"
            
            # Background for text
            text_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(annotated, (x1, y1 - text_size[1] - 10),
                         (x1 + text_size[0], y1), color, -1)
            
            # Draw text
            cv2.putText(annotated, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return annotated
    
    def export_summary(self, signs: List[Dict]) -> Dict:
        """Export summary of detected signs"""
        summary = {
            'total_signs': len(signs),
            'sign_types': {},
            'current_speed_limit': self.current_speed_limit
        }
        
        for sign in signs:
            sign_type = sign['type']
            if sign_type not in summary['sign_types']:
                summary['sign_types'][sign_type] = 0
            summary['sign_types'][sign_type] += 1
        
        return summary

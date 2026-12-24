# """
# Vehicle Detection Module
# Detects and classifies vehicles using YOLOv8
# """
# import cv2
# import numpy as np
# from ultralytics import YOLO
# from typing import List, Tuple, Dict
# import logging

# logger = logging.getLogger(__name__)


# class VehicleDetector:
#     """
#     Advanced vehicle detector using YOLOv8
#     Supports multiple vehicle types with confidence filtering
#     """
    
#     def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.3):
#         """
#         Initialize detector with YOLO model
        
#         Args:
#             model_path: Path to YOLO model weights
#             confidence: Minimum confidence threshold (0-1)
#         """
#         self.model = YOLO(model_path)
#         self.confidence = confidence
        
#         # Vehicle class IDs in COCO dataset
#         self.vehicle_classes = {
#             2: 'car',
#             3: 'motorcycle',
#             5: 'bus',
#             7: 'truck'
#         }
        
#         logger.info(f"Vehicle detector initialized with model: {model_path}")
    
#     def detect(self, frame: np.ndarray, track: bool = True) -> List[Dict]:
#         """
#         Detect vehicles in a frame
        
#         Args:
#             frame: Input image (BGR format)
#             track: Whether to use tracking (YOLO BoT-SORT)
        
#         Returns:
#             List of detections with format:
#             [{
#                 'bbox': [x1, y1, x2, y2],
#                 'confidence': float,
#                 'class_id': int,
#                 'class_name': str,
#                 'track_id': int (if tracking enabled)
#             }]
#         """
#         detections = []
        
#         try:
#             # Run detection/tracking
#             if track:
#                 results = self.model.track(frame, persist=True, conf=self.confidence, 
#                                           classes=list(self.vehicle_classes.keys()))
#             else:
#                 results = self.model(frame, conf=self.confidence, 
#                                     classes=list(self.vehicle_classes.keys()))
            
#             # Process results
#             if results and len(results) > 0:
#                 result = results[0]
                
#                 if result.boxes is not None and len(result.boxes) > 0:
#                     boxes = result.boxes.xyxy.cpu().numpy()
#                     confidences = result.boxes.conf.cpu().numpy()
#                     class_ids = result.boxes.cls.cpu().numpy().astype(int)
                    
#                     # Get track IDs if available
#                     track_ids = None
#                     if hasattr(result.boxes, 'id') and result.boxes.id is not None:
#                         track_ids = result.boxes.id.cpu().numpy().astype(int)
                    
#                     # Build detection list
#                     for i in range(len(boxes)):
#                         class_id = class_ids[i]
                        
#                         detection = {
#                             'bbox': boxes[i].tolist(),
#                             'confidence': float(confidences[i]),
#                             'class_id': int(class_id),
#                             'class_name': self.vehicle_classes.get(class_id, 'unknown')
#                         }
                        
#                         if track_ids is not None:
#                             detection['track_id'] = int(track_ids[i])
                        
#                         detections.append(detection)
        
#         except Exception as e:
#             logger.error(f"Detection error: {e}")
        
#         return detections
    
#     def refine_classification(self, detection: Dict, bbox_area: float) -> str:
#         """
#         Refine vehicle classification based on size
#         Helps distinguish between trucks and cars
        
#         Args:
#             detection: Detection dictionary
#             bbox_area: Bounding box area in pixels
        
#         Returns:
#             Refined class name
#         """
#         class_name = detection['class_name']
        
#         # If detected as car but very large, might be truck
#         if class_name == 'car' and bbox_area > 50000:  # Adjust threshold as needed
#             return 'truck'
        
#         # If detected as truck but small, might be car
#         elif class_name == 'truck' and bbox_area < 20000:
#             return 'car'
        
#         return class_name
    
#     def draw_detections(self, frame: np.ndarray, detections: List[Dict], 
#                        show_track_id: bool = True) -> np.ndarray:
#         """
#         Draw bounding boxes and labels on frame
        
#         Args:
#             frame: Input image
#             detections: List of detections
#             show_track_id: Whether to show tracking IDs
        
#         Returns:
#             Annotated frame
#         """
#         annotated = frame.copy()
        
#         # Color mapping for different vehicle types
#         colors = {
#             'car': (0, 255, 0),       # Green
#             'truck': (0, 0, 255),     # Red
#             'bus': (255, 0, 0),       # Blue
#             'motorcycle': (255, 255, 0)  # Cyan
#         }
        
#         for det in detections:
#             x1, y1, x2, y2 = map(int, det['bbox'])
#             class_name = det['class_name']
#             confidence = det['confidence']
#             color = colors.get(class_name, (255, 255, 255))
            
#             # Draw bounding box
#             cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
#             # Prepare label
#             label = f"{class_name} {confidence:.2f}"
#             if show_track_id and 'track_id' in det:
#                 label = f"ID:{det['track_id']} {label}"
            
#             # Draw label background
#             label_size, baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
#             y1_label = max(y1, label_size[1] + 10)
#             cv2.rectangle(annotated, (x1, y1_label - label_size[1] - 10),
#                          (x1 + label_size[0], y1_label + baseline - 10), color, -1)
            
#             # Draw label text
#             cv2.putText(annotated, label, (x1, y1_label - 7),
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
#         return annotated
    
#     def get_bbox_center(self, bbox: List[float]) -> Tuple[int, int]:
#         """
#         Calculate center point of bounding box
        
#         Args:
#             bbox: [x1, y1, x2, y2]
        
#         Returns:
#             (center_x, center_y)
#         """
#         x1, y1, x2, y2 = bbox
#         center_x = int((x1 + x2) / 2)
#         center_y = int((y1 + y2) / 2)
#         return center_x, center_y
    
#     def get_bbox_area(self, bbox: List[float]) -> float:
#         """Calculate bounding box area"""
#         x1, y1, x2, y2 = bbox
#         return (x2 - x1) * (y2 - y1)
"""
Vehicle Detection Module
Detects and classifies vehicles using YOLOv8
"""
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "ml_models" / "yolov8n.pt"


class VehicleDetector:
    def __init__(self, model_path: Optional[str] = None, confidence: float = 0.3):
        resolved_path = Path(model_path) if model_path is not None else DEFAULT_MODEL_PATH
        if not resolved_path.exists():
            raise FileNotFoundError(f"YOLO model weights not found: {resolved_path}")
        self.model_path = str(resolved_path)
        self.model = YOLO(self.model_path)
        self.confidence = confidence
        
        # Vehicle class IDs in COCO dataset
        self.vehicle_classes = {
            2: 'car',
            3: 'motorcycle',
            5: 'bus',
            7: 'truck'
        }
    
    def detect(self, frame: np.ndarray, track: bool = True) -> List[Dict]:
        detections = []
        try:
            if track:
                results = self.model.track(frame, persist=True, conf=self.confidence, 
                                          classes=list(self.vehicle_classes.keys()), verbose=False)
            else:
                results = self.model(frame, conf=self.confidence, 
                                    classes=list(self.vehicle_classes.keys()), verbose=False)
            
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confidences = result.boxes.conf.cpu().numpy()
                    class_ids = result.boxes.cls.cpu().numpy().astype(int)
                    track_ids = None
                    if hasattr(result.boxes, 'id') and result.boxes.id is not None:
                        track_ids = result.boxes.id.cpu().numpy().astype(int)
                    
                    for i in range(len(boxes)):
                        class_id = class_ids[i]
                        detection = {
                            'bbox': boxes[i].tolist(),
                            'confidence': float(confidences[i]),
                            'class_id': int(class_id),
                            'class_name': self.vehicle_classes.get(class_id, 'unknown')
                        }
                        if track_ids is not None:
                            detection['track_id'] = int(track_ids[i])
                        detections.append(detection)
        except Exception as e:
            logger.error(f"Detection error: {e}")
            raise RuntimeError(f"Vehicle detection failed: {e}") from e
        
        return detections
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """Draws clean bounding boxes with backgrounds"""
        annotated = frame.copy()
        
        # High contrast colors (BGR)
        colors = {
            'car': (0, 255, 0),       # Green
            'truck': (255, 0, 255),   # Magenta
            'bus': (0, 165, 255),     # Orange
            'motorcycle': (0, 255, 255) # Yellow
        }
        
        for det in detections:
            x1, y1, x2, y2 = map(int, det['bbox'])
            class_name = det['class_name']
            conf = det['confidence']
            
            # Default to white if unknown
            color = colors.get(class_name, (255, 255, 255))
            
            # Draw Corner Rectangle (Professional look)
            # Main Box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Label
            label = f"{class_name.upper()} {conf:.2f}"
            if 'track_id' in det:
                label = f"#{det['track_id']} {label}"
            
            # Text Background
            (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(annotated, (x1, y1 - 25), (x1 + w, y1), color, -1)
            
            # Text
            cv2.putText(annotated, label, (x1, y1 - 8),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return annotated
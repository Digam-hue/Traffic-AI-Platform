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
    
    def detect(self, frame: np.ndarray, track: bool = True, min_y_ratio: float = 0.0) -> List[Dict]:
        detections = []
        min_y = frame.shape[0] * max(0.0, min(float(min_y_ratio), 0.9))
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
                        bbox = boxes[i].tolist()
                        # Ignore tiny distant detections above the horizon threshold
                        if min_y > 0 and bbox[3] < min_y:
                            continue
                        class_id = class_ids[i]
                        detection = {
                            'bbox': bbox,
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
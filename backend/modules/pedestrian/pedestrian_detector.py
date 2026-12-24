"""Pedestrian Detection [Coming Soon]"""
from ultralytics import YOLO

class PedestrianDetector:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)
    
    def detect(self, frame):
        """Detect pedestrians [Placeholder]"""
        results = self.model(frame, classes=[0])  # Person class
        detections = []
        
        if results and len(results) > 0:
            for result in results[0].boxes.data:
                detections.append({
                    "bbox": result[:4].tolist(),
                    "confidence": float(result[4])
                })
        
        return detections

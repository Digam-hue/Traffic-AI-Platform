"""
Video Processing Service
Background service for processing videos
"""
import cv2
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class VideoProcessor:
    """Process videos with AI modules"""
    
    def __init__(self, detector, counter=None, speed_estimator=None):
        self.detector = detector
        self.counter = counter
        self.speed_estimator = speed_estimator
    
    def process_video(self, input_path: str, output_path: str, progress_callback=None):
        """Process video file"""
        cap = cv2.VideoCapture(input_path)
        
        # Get properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Create writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        results = {"detections": [], "violations": []}
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect
            detections = self.detector.detect(frame, track=True)
            
            # Count
            if self.counter:
                self.counter.update(detections)
            
            # Speed
            if self.speed_estimator:
                self.speed_estimator.update(detections, frame_count)
            
            # Draw
            annotated = self.detector.draw_detections(frame, detections)
            out.write(annotated)
            
            # Progress
            frame_count += 1
            if progress_callback:
                progress_callback(frame_count / total_frames)
        
        cap.release()
        out.release()
        
        # Get results
        if self.counter:
            results["counts"] = self.counter.get_counts()
        if self.speed_estimator:
            results["violations"] = self.speed_estimator.get_violations()
        
        return results

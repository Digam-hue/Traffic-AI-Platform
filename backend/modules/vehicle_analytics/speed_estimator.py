"""
Speed Estimation Module
Estimates vehicle speed using pixel-to-meter calibration
"""
import numpy as np
from typing import List,Dict, Tuple, Optional
import time
import logging

logger = logging.getLogger(__name__)


class SpeedEstimator:
    """
    Estimate vehicle speeds using calibrated pixel measurements
    """
    
    def __init__(self, fps: float, pixels_per_meter: float, speed_limit: float = 50.0):
        """
        Initialize speed estimator
        
        Args:
            fps: Video frames per second
            pixels_per_meter: Calibration factor (pixels per real-world meter)
            speed_limit: Speed limit in km/h
        """
        self.fps = fps
        self.pixels_per_meter = pixels_per_meter
        self.speed_limit = speed_limit
        
        # Track vehicle positions over time
        self.track_positions: Dict[int, list] = {}
        
        # Store calculated speeds
        self.speeds: Dict[int, float] = {}
        
        # Violation tracking
        self.violations: list = []
        
        logger.info(f"Speed estimator initialized: {fps} fps, {pixels_per_meter:.2f} px/m, limit: {speed_limit} km/h")
    
    def update(self, detections: List[Dict], frame_number: int) -> Dict[int, float]:
        """
        Update speed calculations for detected vehicles
        
        Args:
            detections: List of detections with track_id
            frame_number: Current frame number
        
        Returns:
            Dictionary of {track_id: speed_kmh}
        """
        current_speeds = {}
        
        for detection in detections:
            if 'track_id' not in detection:
                continue
            
            track_id = detection['track_id']
            bbox = detection['bbox']
            
            # Get bottom center of bounding box
            center_x = (bbox[0] + bbox[2]) / 2
            center_y = bbox[3]
            
            # Initialize tracking for new vehicle
            if track_id not in self.track_positions:
                self.track_positions[track_id] = []
            
            # Add current position
            self.track_positions[track_id].append({
                'frame': frame_number,
                'position': (center_x, center_y),
                'timestamp': time.time()
            })
            
            # Keep only recent positions (last 30 frames)
            if len(self.track_positions[track_id]) > 30:
                self.track_positions[track_id] = self.track_positions[track_id][-30:]
            
            # Calculate speed if we have enough position data
            if len(self.track_positions[track_id]) >= 5:  # Need at least 5 positions
                speed = self._calculate_speed(track_id)
                if speed is not None:
                    self.speeds[track_id] = speed
                    current_speeds[track_id] = speed
                    
                    # Check for violation
                    if speed > self.speed_limit:
                        self._log_violation(track_id, speed, detection, frame_number)
        
        return current_speeds
    
    def _calculate_speed(self, track_id: int) -> Optional[float]:
        """
        Calculate speed for a tracked vehicle
        Uses linear regression on recent positions
        
        Args:
            track_id: Vehicle tracking ID
        
        Returns:
            Speed in km/h or None if calculation fails
        """
        try:
            positions = self.track_positions[track_id]
            
            if len(positions) < 5:
                return None
            
            # Use last N positions for more accurate speed
            recent_positions = positions[-10:]
            
            # Calculate pixel distance traveled
            start_pos = recent_positions[0]['position']
            end_pos = recent_positions[-1]['position']
            
            pixel_distance = np.sqrt(
                (end_pos[0] - start_pos[0])**2 + 
                (end_pos[1] - start_pos[1])**2
            )
            
            # Calculate time elapsed
            frame_diff = recent_positions[-1]['frame'] - recent_positions[0]['frame']
            
            if frame_diff == 0:
                return None
            
            time_elapsed = frame_diff / self.fps  # seconds
            
            # Convert to meters and then to km/h
            distance_meters = pixel_distance / self.pixels_per_meter
            speed_mps = distance_meters / time_elapsed
            speed_kmh = speed_mps * 3.6
            
            # Sanity check (reject unrealistic speeds)
            if speed_kmh < 0 or speed_kmh > 200:
                return None
            
            return speed_kmh
        
        except Exception as e:
            logger.debug(f"Speed calculation error for track {track_id}: {e}")
            return None
    
    def _log_violation(self, track_id: int, speed: float, 
                      detection: Dict, frame_number: int):
        """
        Log a speed violation
        
        Args:
            track_id: Vehicle ID
            speed: Measured speed
            detection: Detection data
            frame_number: Frame where violation occurred
        """
        # Check if already logged for this vehicle
        existing = [v for v in self.violations if v['track_id'] == track_id]
        
        if not existing:  # Only log once per vehicle
            violation = {
                'track_id': track_id,
                'speed': speed,
                'speed_limit': self.speed_limit,
                'excess': speed - self.speed_limit,
                'vehicle_class': detection['class_name'],
                'frame_number': frame_number,
                'timestamp': time.time(),
                'bbox': detection['bbox']
            }
            
            self.violations.append(violation)
            logger.warning(f"Speed violation: Track {track_id} at {speed:.1f} km/h (limit: {self.speed_limit})")
    
    def get_speed(self, track_id: int) -> Optional[float]:
        """Get calculated speed for a specific vehicle"""
        return self.speeds.get(track_id)
    
    def get_violations(self) -> list:
        """Get all recorded violations"""
        return self.violations.copy()
    
    def export_violations_csv(self, filepath: str):
        """
        Export violations to CSV file
        
        Args:
            filepath: Output CSV file path
        """
        import csv
        
        if not self.violations:
            logger.info("No violations to export")
            return
        
        with open(filepath, 'w', newline='') as f:
            fieldnames = ['track_id', 'vehicle_class', 'speed', 'speed_limit', 
                         'excess', 'frame_number', 'timestamp']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for violation in self.violations:
                writer.writerow({
                    'track_id': violation['track_id'],
                    'vehicle_class': violation['vehicle_class'],
                    'speed': f"{violation['speed']:.1f}",
                    'speed_limit': f"{violation['speed_limit']:.1f}",
                    'excess': f"{violation['excess']:.1f}",
                    'frame_number': violation['frame_number'],
                    'timestamp': violation['timestamp']
                })
        
        logger.info(f"Exported {len(self.violations)} violations to {filepath}")
    
    def draw_speeds(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw speed labels on vehicles
        
        Args:
            frame: Input image
            detections: List of detections
        
        Returns:
            Annotated frame
        """
        import cv2
        annotated = frame.copy()
        
        for detection in detections:
            if 'track_id' not in detection:
                continue
            
            track_id = detection['track_id']
            speed = self.get_speed(track_id)
            
            if speed is not None:
                bbox = detection['bbox']
                x1, y1, x2, y2 = map(int, bbox)
                
                # Determine color based on speed
                if speed > self.speed_limit:
                    color = (0, 0, 255)  # Red for violations
                    label = f"{speed:.1f} km/h VIOLATION!"
                else:
                    color = (0, 255, 0)  # Green for compliant
                    label = f"{speed:.1f} km/h"
                
                # Draw speed label above detector class label
                cv2.putText(annotated, label, (x1, max(18, y1 - 30)),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
        
        return annotated
    
    def set_speed_limit(self, limit: float):
        """Update speed limit"""
        self.speed_limit = limit
        logger.info(f"Speed limit updated to {limit} km/h")
    
    def reset(self):
        """Reset all tracking data"""
        self.track_positions.clear()
        self.speeds.clear()
        self.violations.clear()
        logger.info("Speed estimator reset")

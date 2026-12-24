"""
Vehicle Counter Module
Handles counting logic for multiple lanes and directions
"""
import numpy as np
from typing import Dict, List, Tuple, Set
import logging
import cv2

logger = logging.getLogger(__name__)

class VehicleCounter:
    def __init__(self, counting_lines: List[Dict], road_type: str = "1-way"):
        self.counting_lines = counting_lines
        self.road_type = road_type
        
        # Track crossed vehicles
        self.crossed_tracks: Dict[str, Set[int]] = {
            line['name']: set() for line in counting_lines
        }
        
        # Count statistics
        self.counts: Dict[str, Dict[str, int]] = {}
        for line in counting_lines:
            self.counts[line['name']] = {
                'car': 0, 'truck': 0, 'bus': 0, 'motorcycle': 0, 'total': 0,
                'up': 0, 'down': 0
            }
        
        # Memory for tracking direction, stable class votes, and flash visual feedback
        self.prev_positions: Dict[int, Tuple[int, int]] = {}
        self.class_votes: Dict[int, Dict[str, int]] = {}
        self.recent_crossings: Set[str] = set()
        self.active_points: List[Tuple[int, int]] = []

    def _stable_class(self, track_id: int, class_name: str) -> str:
        """Majority-vote vehicle class per track ID to prevent car/truck flickering."""
        votes = self.class_votes.setdefault(track_id, {})
        votes[class_name] = votes.get(class_name, 0) + 1
        return max(votes, key=votes.get)

    def update(self, detections: List[Dict]) -> Dict[str, List[Dict]]:
        new_crossings: Dict[str, List[Dict]] = {}
        self.recent_crossings = set()
        self.active_points = []
        
        for detection in detections:
            if 'track_id' not in detection: continue
            
            track_id = detection['track_id']
            bbox = detection['bbox']
            raw_class = detection['class_name']
            class_name = self._stable_class(track_id, raw_class)
            
            # Bottom center of vehicle
            center_x = int((bbox[0] + bbox[2]) / 2)
            center_y = int(bbox[3])
            current_pos = (center_x, center_y)
            self.active_points.append(current_pos)
            
            for line_config in self.counting_lines:
                line_name = line_config['name']
                line_start = line_config['start']
                line_end = line_config['end']
                
                if track_id in self.prev_positions:
                    prev_pos = self.prev_positions[track_id]
                    
                    if self._line_crossed(prev_pos, current_pos, line_start, line_end):
                        if track_id not in self.crossed_tracks[line_name]:
                            self.crossed_tracks[line_name].add(track_id)
                            self.recent_crossings.add(line_name)
                            
                            # Update Counts
                            if class_name in self.counts[line_name]:
                                self.counts[line_name][class_name] += 1
                            self.counts[line_name]['total'] += 1
                            
                            # Direction Logic
                            direction = 'up' if current_pos[1] < prev_pos[1] else 'down'
                            self.counts[line_name][direction] += 1

                            new_crossings.setdefault(line_name, []).append({
                                'track_id': track_id,
                                'class': class_name,
                                'direction': direction
                            })
            
            self.prev_positions[track_id] = current_pos
        
        return new_crossings

    def _line_crossed(self, p1, p2, line_start, line_end) -> bool:
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = line_start
        x4, y4 = line_end
        
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-10: return False
        
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
        return 0 <= t <= 1 and 0 <= u <= 1

    def get_counts(self, line_name: str = None) -> Dict:
        if line_name: return self.counts.get(line_name, {})
        return self.counts

    def draw_lines(self, frame: np.ndarray) -> np.ndarray:
        """
        Draws lines and stats boxes in Top-Left and Top-Right corners
        """
        annotated = frame.copy()
        
        # Get frame dimensions to calculate corners
        height, width = annotated.shape[:2]
        
        # Color Palette (BGR format)
        # Line 1 gets Blue, Line 2 gets Green
        colors = [(255, 0, 0), (0, 255, 0), (0, 165, 255), (0, 0, 255)]
        
        # Draw tracked bottom-center reference dots
        for pt in self.active_points:
            cv2.circle(annotated, pt, 4, (0, 255, 255), -1)

        for i, line_config in enumerate(self.counting_lines):
            line_name = line_config['name']
            start = line_config['start']
            end = line_config['end']
            color = colors[i % len(colors)]
            crossed_now = line_name in self.recent_crossings
            line_color = (0, 0, 255) if crossed_now else color
            line_thick = 7 if crossed_now else 4
            
            # 1. Draw the actual crossing line on the road (flashes red on crossing)
            cv2.line(annotated, start, end, line_color, line_thick)
            cv2.circle(annotated, start, 6, line_color, -1)
            cv2.circle(annotated, end, 6, line_color, -1)
            
            # 2. Prepare Stats Text
            counts = self.counts[line_name]
            lines_of_text = [
                f"{line_name.upper()}",  # Title
                f"Total: {counts['total']}", # Total Count
                f"Car:{counts['car']} Trk:{counts['truck']}", # Row 1
                f"Bus:{counts['bus']} Bik:{counts['motorcycle']}" # Row 2
            ]
            
            # 3. Calculate Text Position (FIXED TO CORNERS)
            box_width = 240
            box_height = 100
            
            if i == 0: 
                # Line 1 -> TOP LEFT
                text_x = 20
                text_y = 20
            else: 
                # Line 2 -> TOP RIGHT
                text_x = width - box_width - 20
                text_y = 20
            
            # 4. Draw Background Box
            overlay = annotated.copy()
            cv2.rectangle(overlay, (text_x, text_y), (text_x + box_width, text_y + box_height), (0, 0, 0), -1)
            alpha = 0.7 # Darker background for better visibility
            cv2.addWeighted(overlay, alpha, annotated, 1 - alpha, 0, annotated)
            
            # Draw Border
            cv2.rectangle(annotated, (text_x, text_y), (text_x + box_width, text_y + box_height), color, 2)
            
            # 5. Write Text
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            font_thick = 2
            text_color = (255, 255, 255) # White text
            
            # Spacing helper
            line_height = 22
            start_text_y = text_y + 25
            
            # Write lines
            for j, line in enumerate(lines_of_text):
                # Use readable bright text for header on dark overlay
                current_color = (255, 220, 100) if (j == 0 and i == 0) else (color if j == 0 else text_color)
                cv2.putText(annotated, line, (text_x + 10, start_text_y + (j * line_height)), 
                           font, font_scale, current_color, font_thick)

        return annotated
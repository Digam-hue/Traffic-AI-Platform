# """
# Vehicle Counter Module
# Handles counting logic for multiple lanes and directions
# """
# import numpy as np
# from typing import Dict, List, Tuple, Set
# import logging

# logger = logging.getLogger(__name__)


# class VehicleCounter:
#     """
#     Multi-lane vehicle counter with direction tracking
#     Supports 1-way and 2-way road configurations
#     """
    
#     def __init__(self, counting_lines: List[Dict], road_type: str = "1-way"):
#         """
#         Initialize counter with counting lines
        
#         Args:
#             counting_lines: List of line definitions
#                 [{
#                     'name': 'Line 1',
#                     'start': (x1, y1),
#                     'end': (x2, y2),
#                     'direction': 'up' or 'down' (optional for 2-way)
#                 }]
#             road_type: "1-way" or "2-way"
#         """
#         self.counting_lines = counting_lines
#         self.road_type = road_type
        
#         # Track which vehicles have crossed which lines
#         self.crossed_tracks: Dict[str, Set[int]] = {
#             line['name']: set() for line in counting_lines
#         }
        
#         # Count statistics per line
#         self.counts: Dict[str, Dict[str, int]] = {}
#         for line in counting_lines:
#             self.counts[line['name']] = {
#                 'car': 0,
#                 'truck': 0,
#                 'bus': 0,
#                 'motorcycle': 0,
#                 'total': 0
#             }
            
#             # For 2-way roads, track both directions
#             if road_type == "2-way":
#                 self.counts[line['name']].update({
#                     'up': 0,
#                     'down': 0
#                 })
        
#         # Previous positions for direction detection
#         self.prev_positions: Dict[int, Tuple[int, int]] = {}
        
#         logger.info(f"Counter initialized with {len(counting_lines)} lines, {road_type} configuration")
    
#     def update(self, detections: List[Dict]) -> Dict[str, Dict]:
#         """
#         Update counts based on new detections
        
#         Args:
#             detections: List of vehicle detections with track_id
        
#         Returns:
#             Dictionary of counts per line
#         """
#         new_crossings = {}
        
#         for detection in detections:
#             if 'track_id' not in detection:
#                 continue
            
#             track_id = detection['track_id']
#             bbox = detection['bbox']
#             class_name = detection['class_name']
            
#             # Calculate bottom center point of bbox (for crossing detection)
#             center_x = int((bbox[0] + bbox[2]) / 2)
#             center_y = int(bbox[3])  # Bottom of bbox
#             current_pos = (center_x, center_y)
            
#             # Check each counting line
#             for line_config in self.counting_lines:
#                 line_name = line_config['name']
#                 line_start = line_config['start']
#                 line_end = line_config['end']
                
#                 # Check if vehicle crossed this line
#                 if track_id in self.prev_positions:
#                     prev_pos = self.prev_positions[track_id]
                    
#                     if self._line_crossed(prev_pos, current_pos, line_start, line_end):
#                         # Check if not already counted for this line
#                         if track_id not in self.crossed_tracks[line_name]:
#                             self.crossed_tracks[line_name].add(track_id)
                            
#                             # Determine direction (for 2-way roads)
#                             direction = None
#                             if self.road_type == "2-way":
#                                 direction = self._get_direction(prev_pos, current_pos)
#                                 self.counts[line_name][direction] += 1
                            
#                             # Update class count
#                             self.counts[line_name][class_name] += 1
#                             self.counts[line_name]['total'] += 1
                            
#                             # Record crossing event
#                             if line_name not in new_crossings:
#                                 new_crossings[line_name] = []
                            
#                             new_crossings[line_name].append({
#                                 'track_id': track_id,
#                                 'class': class_name,
#                                 'direction': direction
#                             })
                            
#                             logger.debug(f"Vehicle {track_id} ({class_name}) crossed {line_name}")
            
#             # Update previous position
#             self.prev_positions[track_id] = current_pos
        
#         return new_crossings
    
#     def _line_crossed(self, p1: Tuple[int, int], p2: Tuple[int, int],
#                      line_start: Tuple[int, int], line_end: Tuple[int, int]) -> bool:
#         """
#         Check if line segment p1-p2 crosses line segment line_start-line_end
#         Uses line intersection algorithm
        
#         Args:
#             p1: Previous position (x, y)
#             p2: Current position (x, y)
#             line_start: Line start point (x, y)
#             line_end: Line end point (x, y)
        
#         Returns:
#             True if segments intersect
#         """
#         x1, y1 = p1
#         x2, y2 = p2
#         x3, y3 = line_start
#         x4, y4 = line_end
        
#         # Calculate determinants
#         denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        
#         if abs(denom) < 1e-10:  # Lines are parallel
#             return False
        
#         t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
#         u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
        
#         # Check if intersection point is within both line segments
#         return 0 <= t <= 1 and 0 <= u <= 1
    
#     def _get_direction(self, prev_pos: Tuple[int, int], 
#                       curr_pos: Tuple[int, int]) -> str:
#         """
#         Determine movement direction (up or down)
        
#         Args:
#             prev_pos: Previous position
#             curr_pos: Current position
        
#         Returns:
#             'up' if moving upward (y decreasing), 'down' if moving downward
#         """
#         _, prev_y = prev_pos
#         _, curr_y = curr_pos
        
#         return 'up' if curr_y < prev_y else 'down'
    
#     def get_counts(self, line_name: str = None) -> Dict:
#         """
#         Get current counts
        
#         Args:
#             line_name: Specific line name, or None for all lines
        
#         Returns:
#             Count dictionary
#         """
#         if line_name:
#             return self.counts.get(line_name, {})
#         return self.counts
    
#     def reset_counts(self, line_name: str = None):
#         """
#         Reset counts for a specific line or all lines
        
#         Args:
#             line_name: Line to reset, or None for all
#         """
#         if line_name:
#             if line_name in self.counts:
#                 for key in self.counts[line_name]:
#                     self.counts[line_name][key] = 0
#                 self.crossed_tracks[line_name].clear()
#         else:
#             for line in self.counting_lines:
#                 name = line['name']
#                 for key in self.counts[name]:
#                     self.counts[name][key] = 0
#                 self.crossed_tracks[name].clear()
        
#         self.prev_positions.clear()
#         logger.info(f"Counts reset for {line_name or 'all lines'}")
    
#     def draw_lines(self, frame: np.ndarray, show_counts: bool = True) -> np.ndarray:
#         """
#         Draw counting lines on frame
        
#         Args:
#             frame: Input image
#             show_counts: Whether to display count statistics
        
#         Returns:
#             Annotated frame
#         """
#         import cv2
#         annotated = frame.copy()
        
#         for i, line_config in enumerate(self.counting_lines):
#             line_name = line_config['name']
#             start = line_config['start']
#             end = line_config['end']
            
#             # Different color for each line
#             colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
#             color = colors[i % len(colors)]
            
#             # Draw line
#             cv2.line(annotated, start, end, color, 3)
            
#             # Draw line name
#             mid_x = (start[0] + end[0]) // 2
#             mid_y = (start[1] + end[1]) // 2
#             cv2.putText(annotated, line_name, (mid_x, mid_y - 10),
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
#             # Show counts if enabled
#             if show_counts:
#                 counts = self.counts[line_name]
                
#                 if self.road_type == "1-way":
#                     text = f"Total: {counts['total']} | Cars: {counts['car']} | Trucks: {counts['truck']}"
#                 else:
#                     text = f"Up: {counts['up']} | Down: {counts['down']} | Total: {counts['total']}"
                
#                 # Draw count background
#                 text_size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
#                 cv2.rectangle(annotated, (10, 30 + i*40), 
#                             (20 + text_size[0], 60 + i*40), color, -1)
                
#                 # Draw count text
#                 cv2.putText(annotated, text, (15, 52 + i*40),
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
#         return annotated
    
#     def export_summary(self) -> Dict:
#         """
#         Export comprehensive count summary
        
#         Returns:
#             Dictionary with all statistics
#         """
#         summary = {
#             'road_type': self.road_type,
#             'lines': []
#         }
        
#         for line_config in self.counting_lines:
#             line_name = line_config['name']
#             counts = self.counts[line_name]
            
#             line_summary = {
#                 'name': line_name,
#                 'position': {
#                     'start': line_config['start'],
#                     'end': line_config['end']
#                 },
#                 'counts': counts.copy(),
#                 'unique_vehicles': len(self.crossed_tracks[line_name])
#             }
            
#             summary['lines'].append(line_summary)
        
#         return summary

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
        
        # Memory for tracking direction
        self.prev_positions: Dict[int, Tuple[int, int]] = {}

    def update(self, detections: List[Dict]) -> Dict[str, Dict]:
        new_crossings = {}
        
        for detection in detections:
            if 'track_id' not in detection: continue
            
            track_id = detection['track_id']
            bbox = detection['bbox']
            class_name = detection['class_name']
            
            # Bottom center of vehicle
            center_x = int((bbox[0] + bbox[2]) / 2)
            center_y = int(bbox[3])
            current_pos = (center_x, center_y)
            
            for line_config in self.counting_lines:
                line_name = line_config['name']
                line_start = line_config['start']
                line_end = line_config['end']
                
                if track_id in self.prev_positions:
                    prev_pos = self.prev_positions[track_id]
                    
                    if self._line_crossed(prev_pos, current_pos, line_start, line_end):
                        if track_id not in self.crossed_tracks[line_name]:
                            self.crossed_tracks[line_name].add(track_id)
                            
                            # Update Counts
                            self.counts[line_name][class_name] += 1
                            self.counts[line_name]['total'] += 1
                            
                            # Direction Logic
                            direction = 'up' if current_pos[1] < prev_pos[1] else 'down'
                            self.counts[line_name][direction] += 1
            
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

    # def draw_lines(self, frame: np.ndarray) -> np.ndarray:
    #     """
    #     Draws professional looking lines and detailed stats overlay
    #     """
    #     annotated = frame.copy()
        
    #     # Color Palette (BGR format)
    #     # Line 1 (Left) gets Blue, Line 2 (Right) gets Green
    #     colors = [(255, 0, 0), (0, 255, 0), (0, 165, 255), (0, 0, 255)]
        
    #     for i, line_config in enumerate(self.counting_lines):
    #         line_name = line_config['name']
    #         start = line_config['start']
    #         end = line_config['end']
    #         color = colors[i % len(colors)]
            
    #         # 1. Draw the actual crossing line (Thicker)
    #         cv2.line(annotated, start, end, color, 4)
    #         # Draw endpoints for visibility
    #         cv2.circle(annotated, start, 6, color, -1)
    #         cv2.circle(annotated, end, 6, color, -1)
            
    #         # 2. Prepare Stats Text
    #         counts = self.counts[line_name]
            
    #         # Format: Header
    #         #         Car: 10  Truck: 5
    #         #         Bus: 2   Bike: 15
    #         lines_of_text = [
    #             f"{line_name.upper()} | Total: {counts['total']}",
    #             f"Car: {counts['car']}  Truck: {counts['truck']}",
    #             f"Bus: {counts['bus']}   Bike: {counts['motorcycle']}"
    #         ]
            
    #         # 3. Calculate Text Position (Above the line center)
    #         mid_x = int((start[0] + end[0]) / 2)
    #         mid_y = int((start[1] + end[1]) / 2)
            
    #         # Shift text box depending on line index to avoid overlap
    #         text_x = mid_x - 100
    #         text_y = mid_y - 80 if i == 0 else mid_y + 40
            
    #         # 4. Draw Background Box (Manual implementation of cvzone.putTextRect)
    #         box_width = 220
    #         box_height = 85
            
    #         # Draw semi-transparent background
    #         overlay = annotated.copy()
    #         cv2.rectangle(overlay, (text_x, text_y), (text_x + box_width, text_y + box_height), (0, 0, 0), -1)
    #         alpha = 0.6 # Transparency
    #         cv2.addWeighted(overlay, alpha, annotated, 1 - alpha, 0, annotated)
            
    #         # Draw Border
    #         cv2.rectangle(annotated, (text_x, text_y), (text_x + box_width, text_y + box_height), color, 2)
            
    #         # 5. Write Text
    #         font = cv2.FONT_HERSHEY_SIMPLEX
    #         font_scale = 0.6
    #         font_thick = 2
            
    #         # Header (White)
    #         cv2.putText(annotated, lines_of_text[0], (text_x + 10, text_y + 25), font, font_scale, (255, 255, 255), 2)
    #         # Row 1 (Color matching line)
    #         cv2.putText(annotated, lines_of_text[1], (text_x + 10, text_y + 50), font, font_scale, color, 2)
    #         # Row 2 (Color matching line)
    #         cv2.putText(annotated, lines_of_text[2], (text_x + 10, text_y + 75), font, font_scale, color, 2)

    #     return annotated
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
        
        for i, line_config in enumerate(self.counting_lines):
            line_name = line_config['name']
            start = line_config['start']
            end = line_config['end']
            color = colors[i % len(colors)]
            
            # 1. Draw the actual crossing line on the road
            cv2.line(annotated, start, end, color, 4)
            cv2.circle(annotated, start, 6, color, -1)
            cv2.circle(annotated, end, 6, color, -1)
            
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
"""
Video Processing Utilities
Helper functions for video manipulation and analysis
"""
import cv2
import numpy as np
from typing import Tuple, Optional
from pathlib import Path


def get_video_properties(video_path: str) -> dict:
    """Get video file properties"""
    cap = cv2.VideoCapture(video_path)
    
    props = {
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "total_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        "duration": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS),
        "codec": int(cap.get(cv2.CAP_PROP_FOURCC))
    }
    
    cap.release()
    return props


def resize_frame(frame: np.ndarray, width: int = None, height: int = None) -> np.ndarray:
    """Resize frame maintaining aspect ratio"""
    h, w = frame.shape[:2]
    
    if width and not height:
        aspect_ratio = w / h
        height = int(width / aspect_ratio)
    elif height and not width:
        aspect_ratio = w / h
        width = int(height * aspect_ratio)
    
    return cv2.resize(frame, (width, height))


def create_video_writer(output_path: str, fps: float, frame_size: Tuple[int, int], 
                       codec: str = 'mp4v') -> cv2.VideoWriter:
    """Create video writer object"""
    fourcc = cv2.VideoWriter_fourcc(*codec)
    return cv2.VideoWriter(output_path, fourcc, fps, frame_size)


def extract_frames(video_path: str, output_dir: str, interval: int = 30):
    """Extract frames from video at specified interval"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    saved_count = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame_count % interval == 0:
            output_path = Path(output_dir) / f"frame_{saved_count:06d}.jpg"
            cv2.imwrite(str(output_path), frame)
            saved_count += 1
        
        frame_count += 1
    
    cap.release()
    return saved_count


def draw_roi(frame: np.ndarray, points: list, color: Tuple[int, int, int] = (0, 255, 0)) -> np.ndarray:
    """Draw region of interest on frame"""
    pts = np.array(points, np.int32)
    pts = pts.reshape((-1, 1, 2))
    return cv2.polylines(frame, [pts], True, color, 2)


def calculate_fps(start_time: float, frame_count: int) -> float:
    """Calculate actual processing FPS"""
    import time
    elapsed = time.time() - start_time
    return frame_count / elapsed if elapsed > 0 else 0

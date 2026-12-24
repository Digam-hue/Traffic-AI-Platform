"""Image Processing Utilities"""
import cv2
import numpy as np

def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
    """Rotate image by angle"""
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(image, matrix, (w, h))

def adjust_brightness(image: np.ndarray, value: int = 30) -> np.ndarray:
    """Adjust image brightness"""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    v = cv2.add(v, value)
    v = np.clip(v, 0, 255)
    final_hsv = cv2.merge((h, s, v))
    return cv2.cvtColor(final_hsv, cv2.COLOR_HSV2BGR)

def crop_bbox(image: np.ndarray, bbox: list) -> np.ndarray:
    """Crop image using bounding box"""
    x1, y1, x2, y2 = map(int, bbox)
    return image[y1:y2, x1:x2]
EOF

cat > /home/claude/traffic-ai-platform/backend/utils/metrics.py << 'EOF'
"""Performance Metrics Utilities"""
import time
from functools import wraps

def measure_time(func):
    """Decorator to measure function execution time"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.2f} seconds")
        return result
    return wrapper

class PerformanceMonitor:
    """Monitor processing performance"""
    def __init__(self):
        self.start_time = None
        self.frame_times = []
    
    def start(self):
        self.start_time = time.time()
    
    def record_frame(self):
        if self.start_time:
            self.frame_times.append(time.time())
    
    def get_fps(self) -> float:
        if len(self.frame_times) < 2:
            return 0.0
        elapsed = self.frame_times[-1] - self.start_time
        return len(self.frame_times) / elapsed if elapsed > 0 else 0.0

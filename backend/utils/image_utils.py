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

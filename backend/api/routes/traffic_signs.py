"""
Traffic Signs API Routes
Endpoints for traffic sign detection and classification
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
import sys
from pathlib import Path
import cv2
import numpy as np

backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from modules.traffic_signs.sign_detection import TrafficSignDetector

router = APIRouter()


class SignDetectionResponse(BaseModel):
    total_detected: int
    signs: List[dict]
    current_speed_limit: Optional[int] = None


@router.post("/detect", response_model=SignDetectionResponse)
async def detect_traffic_signs(
    file: UploadFile = File(...),
    confidence: float = 0.6
):
    """
    Detect and classify traffic signs in image
    
    - Detects sign regions
    - Classifies sign types
    - Extracts speed limits
    """
    # Read image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    # Initialize detector
    detector = TrafficSignDetector(confidence=confidence)
    
    # Detect signs
    signs = detector.detect_signs(image)
    
    return SignDetectionResponse(
        total_detected=len(signs),
        signs=signs,
        current_speed_limit=detector.get_current_speed_limit()
    )


@router.get("/types")
async def get_sign_types():
    """Get supported traffic sign types"""
    return {
        "sign_types": [
            "speed_limit_20", "speed_limit_30", "speed_limit_40",
            "speed_limit_50", "speed_limit_60", "speed_limit_80",
            "speed_limit_100", "stop", "yield", "no_entry",
            "pedestrian_crossing", "school_zone", "construction",
            "warning"
        ],
        "total": 14
    }


@router.post("/classify")
async def classify_sign(
    file: UploadFile = File(...),
    sign_type: Optional[str] = None
):
    """
    Classify a cropped traffic sign image
    """
    # Read image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Placeholder for classification
    return {
        "predicted_type": "stop",
        "confidence": 0.95
    }

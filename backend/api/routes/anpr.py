"""
ANPR API Routes
Endpoints for license plate detection and recognition
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path
import cv2
import numpy as np

backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from api.dependencies import validate_image_file
from modules.anpr.plate_recognition import PlateDetector

router = APIRouter()


class PlateDetectionRequest(BaseModel):
    ocr_backend: str = "easyocr"
    confidence: float = 0.5
    blacklist: Optional[List[str]] = []


class PlateDetectionResponse(BaseModel):
    total_detected: int
    plates: List[dict]
    alerts: List[str]


class BlacklistRequest(BaseModel):
    plate_number: str


@router.post("/detect", response_model=PlateDetectionResponse)
async def detect_plates(
    file: UploadFile = File(...),
    ocr_backend: str = "easyocr",
    confidence: float = 0.5,
    blacklist: Optional[str] = None
):
    """
    Detect and recognize license plates in image
    
    - Detects plate regions
    - Performs OCR
    - Checks against blacklist
    """
    # Read image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    # Initialize detector
    try:
        detector = PlateDetector(ocr_backend=ocr_backend, confidence=confidence)
    except ImportError as e:
        raise HTTPException(
            status_code=500,
            detail=f"OCR backend not available: {str(e)}"
        )
    
    # Add blacklist
    if blacklist:
        for plate in blacklist.split(','):
            detector.add_to_blacklist(plate.strip())
    
    # Process
    results = detector.process_frame(image)
    
    # Collect alerts
    alerts = [r['text'] for r in results if r.get('alert', False)]
    
    return PlateDetectionResponse(
        total_detected=len(results),
        plates=results,
        alerts=alerts
    )


@router.post("/blacklist/add")
async def add_to_blacklist(request: BlacklistRequest):
    """Add plate to blacklist"""
    # In production, store in database
    return {
        "message": f"Plate {request.plate_number} added to blacklist",
        "plate": request.plate_number
    }


@router.delete("/blacklist/remove/{plate_number}")
async def remove_from_blacklist(plate_number: str):
    """Remove plate from blacklist"""
    return {
        "message": f"Plate {plate_number} removed from blacklist",
        "plate": plate_number
    }


@router.get("/blacklist")
async def get_blacklist():
    """Get all blacklisted plates"""
    # In production, fetch from database
    return {
        "blacklist": [],
        "count": 0
    }


@router.post("/validate")
async def validate_plate(plate_number: str):
    """
    Validate plate number format
    Checks against known patterns
    """
    import re
    
    patterns = {
        "indian": r'[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,2}\s?\d{1,4}',
        "us": r'[A-Z]{3}\s?\d{3,4}',
        "eu": r'[A-Z]{1,3}\s?\d{1,4}\s?[A-Z]{0,2}'
    }
    
    matches = {}
    for region, pattern in patterns.items():
        if re.match(pattern, plate_number.upper()):
            matches[region] = True
        else:
            matches[region] = False
    
    return {
        "plate": plate_number,
        "valid": any(matches.values()),
        "matches": matches
    }


@router.get("/ocr-backends")
async def get_ocr_backends():
    """Get available OCR backends"""
    return {
        "backends": [
            {
                "name": "easyocr",
                "accuracy": "High",
                "speed": "Medium",
                "recommended": True
            },
            {
                "name": "paddleocr",
                "accuracy": "High",
                "speed": "Fast",
                "recommended": False
            },
            {
                "name": "tesseract",
                "accuracy": "Medium",
                "speed": "Fast",
                "recommended": False
            }
        ]
    }

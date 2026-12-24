"""
Pydantic Schemas
Data validation models for API requests and responses
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class VehicleType(str, Enum):
    CAR = "car"
    TRUCK = "truck"
    BUS = "bus"
    MOTORCYCLE = "motorcycle"
    BICYCLE = "bicycle"


class ViolationType(str, Enum):
    SPEED = "speed"
    RED_LIGHT = "red_light"
    STOP_SIGN = "stop_sign"
    PARKING = "parking"
    LANE = "lane"


class Detection(BaseModel):
    """Vehicle detection schema"""
    track_id: int
    class_id: int
    class_name: str
    confidence: float
    bbox: List[float] = Field(..., min_items=4, max_items=4)
    timestamp: datetime = Field(default_factory=datetime.now)


class VehicleCount(BaseModel):
    """Vehicle counting schema"""
    line_name: str
    total: int
    cars: int = 0
    trucks: int = 0
    buses: int = 0
    motorcycles: int = 0
    up: Optional[int] = None  # For 2-way roads
    down: Optional[int] = None


class SpeedViolation(BaseModel):
    """Speed violation schema"""
    track_id: int
    vehicle_type: VehicleType
    speed: float
    speed_limit: float
    excess: float
    timestamp: datetime
    location: Optional[str] = None
    plate_number: Optional[str] = None


class PlateDetection(BaseModel):
    """License plate detection schema"""
    text: str
    confidence: float
    bbox: List[int] = Field(..., min_items=4, max_items=4)
    status: str = "normal"  # normal, blacklist, whitelist
    
    @validator('text')
    def validate_plate_text(cls, v):
        if not v or len(v) < 3:
            raise ValueError('Plate text too short')
        return v.upper()


class TrafficSign(BaseModel):
    """Traffic sign schema"""
    sign_type: str
    confidence: float
    bbox: List[int] = Field(..., min_items=4, max_items=4)
    speed_limit: Optional[int] = None


class ParkingSpotSchema(BaseModel):
    """Parking spot schema"""
    spot_id: str
    coordinates: List[List[int]]  # Polygon points
    occupied: bool
    vehicle_type: Optional[VehicleType] = None
    entry_time: Optional[datetime] = None
    duration_minutes: Optional[float] = None


class CameraConfig(BaseModel):
    """Camera configuration schema"""
    camera_id: str
    name: str
    location: str
    rtsp_url: Optional[str] = None
    fps: int = 30
    resolution: List[int] = [1920, 1080]
    calibration: Optional[dict] = None


class ProcessingTask(BaseModel):
    """Background processing task schema"""
    task_id: str
    status: str  # queued, processing, completed, failed
    progress: float = 0.0
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class AnalyticsReport(BaseModel):
    """Analytics report schema"""
    report_id: str
    period_start: datetime
    period_end: datetime
    total_vehicles: int
    total_violations: int
    average_speed: float
    peak_hours: List[int]
    vehicle_distribution: dict
    generated_at: datetime = Field(default_factory=datetime.now)

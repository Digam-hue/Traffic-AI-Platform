"""
Core Configuration Module
Manages all application settings and environment variables
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Project Info
    PROJECT_NAME: str = "Traffic AI Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/traffic_ai"
    MONGO_URL: str = "mongodb://localhost:27017/traffic_ai"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Storage
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET: str = "traffic-videos"
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Model Paths
    YOLO_MODEL_PATH: str = "./ml_models/yolov8n.pt"
    PLATE_MODEL_PATH: str = "./ml_models/license_plate_detector.pt"
    SIGN_MODEL_PATH: str = "./ml_models/traffic_sign_classifier.h5"
    
    # Processing
    MAX_CONCURRENT_VIDEOS: int = 5
    GPU_ENABLED: bool = True
    DEVICE: str = "cuda"
    
    # Security
    SECRET_KEY: str = "change-this-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Email
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    TEMP_DIR: Path = BASE_DIR / "temp"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Create necessary directories
def setup_directories():
    """Create required directories if they don't exist"""
    settings = get_settings()
    for directory in [settings.UPLOAD_DIR, settings.OUTPUT_DIR, settings.TEMP_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


# Vehicle classes mapping
VEHICLE_CLASSES = {
    'car': 2,
    'truck': 7,
    'bus': 5,
    'motorcycle': 3,
    'bicycle': 1
}

# Traffic sign types
TRAFFIC_SIGN_TYPES = {
    'speed_limit_20': 0,
    'speed_limit_30': 1,
    'speed_limit_40': 2,
    'speed_limit_50': 3,
    'speed_limit_60': 4,
    'speed_limit_80': 5,
    'speed_limit_100': 6,
    'stop': 7,
    'yield': 8,
    'no_entry': 9,
    'pedestrian_crossing': 10,
    'school_zone': 11,
    'construction': 12,
    'warning': 13
}

# Default speed limits by road type (km/h)
DEFAULT_SPEED_LIMITS = {
    'highway': 100,
    'urban': 50,
    'residential': 30,
    'school_zone': 20
}

# Violation thresholds
VIOLATION_CONFIG = {
    'speed_threshold_multiplier': 1.1,  # 10% over limit
    'min_confidence': 0.5,
    'red_light_grace_period': 0.5  # seconds
}

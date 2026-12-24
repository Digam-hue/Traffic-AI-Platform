"""
SQLAlchemy Database Models
ORM models for PostgreSQL database
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from core.database import Base


class Vehicle(Base):
    """Vehicle detections table"""
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    track_id = Column(Integer, index=True)
    vehicle_type = Column(String(50))
    confidence = Column(Float)
    bbox = Column(JSON)
    camera_id = Column(String(50), index=True)
    timestamp = Column(DateTime, default=func.now(), index=True)
    metadata = Column(JSON)
    
    # Relationships
    violations = relationship("Violation", back_populates="vehicle")


class Violation(Base):
    """Traffic violations table"""
    __tablename__ = "violations"
    
    id = Column(Integer, primary_key=True, index=True)
    violation_type = Column(String(50), index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    plate_number = Column(String(20), index=True)
    speed = Column(Float, nullable=True)
    speed_limit = Column(Float, nullable=True)
    evidence_url = Column(String(500))
    location = Column(String(200))
    camera_id = Column(String(50))
    severity = Column(String(20))
    fine_amount = Column(Float, nullable=True)
    status = Column(String(20), default="pending")  # pending, issued, paid
    timestamp = Column(DateTime, default=func.now(), index=True)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="violations")


class LicensePlate(Base):
    """License plate detections table"""
    __tablename__ = "license_plates"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(20), index=True)
    confidence = Column(Float)
    camera_id = Column(String(50))
    bbox = Column(JSON)
    ocr_backend = Column(String(20))
    is_blacklisted = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=func.now(), index=True)
    metadata = Column(JSON)


class Blacklist(Base):
    """Blacklisted license plates"""
    __tablename__ = "blacklist"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(20), unique=True, index=True)
    reason = Column(Text)
    added_by = Column(String(100))
    added_at = Column(DateTime, default=func.now())
    active = Column(Boolean, default=True)


class TrafficSignDetection(Base):
    """Traffic sign detections table"""
    __tablename__ = "traffic_signs"
    
    id = Column(Integer, primary_key=True, index=True)
    sign_type = Column(String(50), index=True)
    confidence = Column(Float)
    camera_id = Column(String(50))
    bbox = Column(JSON)
    speed_limit = Column(Integer, nullable=True)
    timestamp = Column(DateTime, default=func.now(), index=True)
    location = Column(String(200))


class ParkingSpot(Base):
    """Parking spots table"""
    __tablename__ = "parking_spots"
    
    id = Column(Integer, primary_key=True, index=True)
    spot_id = Column(String(50), unique=True, index=True)
    lot_id = Column(String(50), index=True)
    coordinates = Column(JSON)
    occupied = Column(Boolean, default=False)
    vehicle_type = Column(String(50), nullable=True)
    plate_number = Column(String(20), nullable=True)
    entry_time = Column(DateTime, nullable=True)
    exit_time = Column(DateTime, nullable=True)
    duration_minutes = Column(Float, nullable=True)
    fee = Column(Float, nullable=True)


class Camera(Base):
    """Cameras table"""
    __tablename__ = "cameras"
    
    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String(50), unique=True, index=True)
    name = Column(String(100))
    location = Column(String(200))
    rtsp_url = Column(String(500))
    status = Column(String(20), default="active")  # active, inactive, maintenance
    fps = Column(Integer, default=30)
    resolution_width = Column(Integer, default=1920)
    resolution_height = Column(Integer, default=1080)
    calibration_data = Column(JSON)
    created_at = Column(DateTime, default=func.now())
    last_active = Column(DateTime)


class ProcessingJob(Base):
    """Background processing jobs table"""
    __tablename__ = "processing_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(50), unique=True, index=True)
    job_type = Column(String(50))  # vehicle_analytics, anpr, etc.
    status = Column(String(20), index=True)  # queued, processing, completed, failed
    progress = Column(Float, default=0.0)
    input_path = Column(String(500))
    output_path = Column(String(500), nullable=True)
    config = Column(JSON)
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)


class DailyReport(Base):
    """Daily analytics reports table"""
    __tablename__ = "daily_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_date = Column(DateTime, index=True)
    total_vehicles = Column(Integer, default=0)
    total_violations = Column(Integer, default=0)
    vehicle_distribution = Column(JSON)  # {car: 100, truck: 50, ...}
    peak_hours = Column(JSON)  # [8, 9, 17, 18]
    average_speed = Column(Float)
    generated_at = Column(DateTime, default=func.now())

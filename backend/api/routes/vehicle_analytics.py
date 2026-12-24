"""
Vehicle Analytics API Routes
Endpoints for vehicle detection, counting, and speed estimation
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import Optional, List
import sys
from pathlib import Path
import tempfile
import uuid

backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from api.dependencies import validate_video_file, rate_limit
from modules.vehicle_analytics.detector import VehicleDetector
from modules.vehicle_analytics.counter import VehicleCounter
from modules.vehicle_analytics.speed_estimator import SpeedEstimator

router = APIRouter()

# Store processing tasks
processing_tasks = {}


class ProcessVideoRequest(BaseModel):
    confidence: float = 0.3
    enable_tracking: bool = True
    enable_speed: bool = True
    fps: int = 30
    pixels_per_meter: float = 50.0
    speed_limit: float = 50.0
    road_type: str = "1-way"


class CountingLine(BaseModel):
    name: str
    start: List[int]
    end: List[int]


class ProcessVideoResponse(BaseModel):
    task_id: str
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: float
    result: Optional[dict] = None


@router.post("/process", response_model=ProcessVideoResponse)
async def process_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    config: ProcessVideoRequest = Depends(),
    validated_file: UploadFile = Depends(validate_video_file)
):
    """
    Process video for vehicle analytics
    
    - Detects vehicles
    - Counts vehicles across lines
    - Estimates speeds
    - Detects violations
    """
    # Generate task ID
    task_id = str(uuid.uuid4())
    
    # Save uploaded file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
    temp_file.write(await file.read())
    temp_file.close()
    
    # Initialize task
    processing_tasks[task_id] = {
        "status": "queued",
        "progress": 0.0,
        "input_file": temp_file.name,
        "config": config.dict()
    }
    
    # Add to background tasks
    background_tasks.add_task(
        process_video_task,
        task_id,
        temp_file.name,
        config
    )
    
    return ProcessVideoResponse(
        task_id=task_id,
        status="queued",
        message="Video processing started"
    )


async def process_video_task(task_id: str, video_path: str, config: ProcessVideoRequest):
    """Background task to process video"""
    import cv2
    
    try:
        processing_tasks[task_id]["status"] = "processing"
        
        # Initialize modules
        detector = VehicleDetector(confidence=config.confidence)
        
        counting_lines = [
            {'name': 'Line 1', 'start': (100, 300), 'end': (700, 300)}
        ]
        counter = VehicleCounter(counting_lines, config.road_type)
        
        speed_est = None
        if config.enable_speed:
            speed_est = SpeedEstimator(
                config.fps,
                config.pixels_per_meter,
                config.speed_limit
            )
        
        # Process video
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frame_count = 0
        results = {
            "total_vehicles": 0,
            "counts": {},
            "violations": []
        }
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect
            detections = detector.detect(frame, track=config.enable_tracking)
            
            # Count
            counter.update(detections)
            
            # Speed
            if speed_est:
                speed_est.update(detections, frame_count)
            
            # Update progress
            frame_count += 1
            processing_tasks[task_id]["progress"] = frame_count / total_frames
        
        cap.release()
        
        # Get results
        results["counts"] = counter.get_counts()
        if speed_est:
            results["violations"] = speed_est.get_violations()
        
        # Update task
        processing_tasks[task_id]["status"] = "completed"
        processing_tasks[task_id]["result"] = results
    
    except Exception as e:
        processing_tasks[task_id]["status"] = "failed"
        processing_tasks[task_id]["error"] = str(e)


@router.get("/status/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Get processing task status"""
    if task_id not in processing_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = processing_tasks[task_id]
    
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        progress=task.get("progress", 0.0),
        result=task.get("result")
    )


@router.post("/detect-realtime")
async def detect_realtime(
    file: UploadFile = File(...),
    confidence: float = 0.3
):
    """
    Real-time vehicle detection on single image
    Returns detections immediately
    """
    import cv2
    import numpy as np
    
    # Read image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Detect
    detector = VehicleDetector(confidence=confidence)
    detections = detector.detect(image, track=False)
    
    return {
        "total_detected": len(detections),
        "detections": detections
    }


@router.get("/models/available")
async def get_available_models():
    """Get list of available detection models"""
    return {
        "models": [
            {
                "name": "YOLOv8n",
                "size": "6.3MB",
                "speed": "Fast",
                "accuracy": "Good"
            },
            {
                "name": "YOLOv8s",
                "size": "21.5MB",
                "speed": "Medium",
                "accuracy": "Better"
            },
            {
                "name": "YOLOv8m",
                "size": "49.7MB",
                "speed": "Slower",
                "accuracy": "Best"
            }
        ]
    }

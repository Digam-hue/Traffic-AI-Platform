"""
FastAPI Main Application
Provides REST API endpoints for all traffic AI modules
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
from pathlib import Path
import logging

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from core.config import get_settings
from api.routes import vehicle_analytics, anpr, parking, traffic_signs, violations, analytics

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Enterprise Traffic AI Platform API",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    vehicle_analytics.router,
    prefix=f"{settings.API_V1_STR}/vehicle-analytics",
    tags=["Vehicle Analytics"]
)

app.include_router(
    anpr.router,
    prefix=f"{settings.API_V1_STR}/anpr",
    tags=["ANPR"]
)

app.include_router(
    parking.router,
    prefix=f"{settings.API_V1_STR}/parking",
    tags=["Parking"]
)

app.include_router(
    traffic_signs.router,
    prefix=f"{settings.API_V1_STR}/traffic-signs",
    tags=["Traffic Signs"]
)

app.include_router(
    violations.router,
    prefix=f"{settings.API_V1_STR}/violations",
    tags=["Violations"]
)

app.include_router(
    analytics.router,
    prefix=f"{settings.API_V1_STR}/analytics",
    tags=["Analytics"]
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Traffic AI Platform API",
        "version": settings.VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }


@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    logger.info(f"API documentation available at /docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("Shutting down application")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=settings.API_WORKERS
    )

"""
Database Configuration
SQLAlchemy setup for PostgreSQL and MongoDB connections
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from core.config import get_settings

settings = get_settings()

# PostgreSQL Setup
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# MongoDB Setup
try:
    mongo_client = MongoClient(settings.MONGO_URL)
    mongo_db = mongo_client.get_database()
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    mongo_client = None
    mongo_db = None


def get_mongo_db():
    """Get MongoDB database"""
    return mongo_db


# Initialize database
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

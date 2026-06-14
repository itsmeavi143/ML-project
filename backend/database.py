"""
Database setup using SQLAlchemy + SQLite.
Tables: dataset_metadata, forecast_requests, forecast_results, model_metrics
"""
import os
import logging
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, Float, String, DateTime, Text, JSON
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

logger = logging.getLogger(__name__)

# Database file lives next to main.py
DB_PATH = os.path.join(os.path.dirname(__file__), "aqi_platform.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class DatasetMetadata(Base):
    __tablename__ = "dataset_metadata"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow)


class ForecastRequest(Base):
    __tablename__ = "forecast_requests"
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String, nullable=False)
    horizon = Column(Integer, nullable=False)
    requested_at = Column(DateTime, default=datetime.utcnow)


class ForecastResult(Base):
    __tablename__ = "forecast_results"
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, nullable=False)
    date = Column(String, nullable=False)
    predicted_aqi = Column(Float, nullable=False)
    confidence_lower = Column(Float)
    confidence_upper = Column(Float)
    category = Column(String)


class ModelMetric(Base):
    __tablename__ = "model_metrics"
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String, unique=True, nullable=False)
    mae = Column(Float)
    rmse = Column(Float)
    r2 = Column(Float)
    mape = Column(Float)
    training_time_seconds = Column(Float)
    feature_importance = Column(JSON)
    trained_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Create all tables if they don't exist."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info(f"Database initialised at {DB_PATH}")
    except Exception as e:
        logger.error(f"Database init failed: {e}")
        raise


def get_db():
    """FastAPI dependency — yields a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

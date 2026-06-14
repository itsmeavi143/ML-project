"""
FastAPI application entry point.
Bangalore AQI Forecasting & Model Comparison Platform v2.0
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB → load data → load/train models."""
    from database import init_db
    from services.data_loader import DataLoader
    from services.train_models import ModelTrainer

    logger.info("═" * 55)
    logger.info("  Bangalore AQI Forecasting Platform  v2.0  starting…")
    logger.info("═" * 55)

    logger.info("[1/3] Initialising database…")
    init_db()

    from update_dataset import update_data_on_startup
    logger.info("[1.5/3] Checking for new Open-Meteo dataset updates…")
    update_data_on_startup()

    logger.info("[2/3] Loading dataset…")
    DataLoader.get_instance()

    logger.info("[3/3] Loading or training ML models…")
    trainer = ModelTrainer.get_instance()
    trainer.load_or_train()

    logger.info("✓ Application ready — http://localhost:8000")
    logger.info("  API docs: http://localhost:8000/docs")
    yield
    logger.info("Shutting down…")


app = FastAPI(
    title="Bangalore AQI Forecasting API",
    description=(
        "Professional ML forecasting platform for Bangalore AQI. "
        "Supports Linear Regression, Random Forest, XGBoost, LSTM, and Ensemble."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# CORS — allow Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from api.routes import dashboard, analytics, dataset, comparison, models, forecast

app.include_router(dashboard.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(dataset.router, prefix="/api")
app.include_router(comparison.router, prefix="/api")
app.include_router(models.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")


@app.get("/", tags=["Health"])
def root():
    return {
        "name": "Bangalore AQI Forecasting API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health", tags=["Health"])
def health():
    from services.train_models import ModelTrainer
    trainer = ModelTrainer.get_instance()
    available = [k for k in ["linear", "random_forest", "xgboost", "lstm"]
                 if trainer.get_model(k) is not None]
    return {"status": "healthy", "models_loaded": available}


@app.get("/api/train", tags=["Admin"])
def trigger_training():
    """Force re-train all models (admin endpoint)."""
    from services.train_models import ModelTrainer
    trainer = ModelTrainer.get_instance()
    trainer._prepare_data()
    trainer._train_all()
    return {"status": "training_complete"}

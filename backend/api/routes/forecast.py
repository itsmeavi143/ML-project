"""
Forecast API — POST /api/forecast
Generates N-day ahead AQI forecast using the selected model.
Logs request/results to SQLite.
"""
import logging
from fastapi import APIRouter, HTTPException
from api.schemas import ForecastRequest, ForecastResponse, ForecastPoint, ModelAccuracy
from services.forecast_service import generate_forecast, get_forecast_confidence_score
from services.train_models import ModelTrainer
from database import SessionLocal, ForecastRequest as ForecastRequestDB, ForecastResult

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Forecast"])

DISPLAY_NAMES = {
    "linear": "Linear Regression",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "svr": "Support Vector Regressor",
    "lstm": "LSTM / Neural Net",
    "ensemble": "Ensemble",
}

VALID_MODELS = {"linear", "random_forest", "xgboost", "svr", "lstm", "ensemble"}


@router.post("/forecast", response_model=ForecastResponse)
def post_forecast(request: ForecastRequest):
    if request.model not in VALID_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model '{request.model}'. Choose from: {sorted(VALID_MODELS)}"
        )

    trainer = ModelTrainer.get_instance()
    if request.model != "ensemble" and trainer.get_model(request.model) is None:
        raise HTTPException(
            status_code=503,
            detail=f"Model '{request.model}' is not trained or not available. "
                   "Try running /api/comparison?refresh=true first."
        )

    logger.info(f"Forecast request: model={request.model}, horizon={request.horizon}")

    try:
        raw_predictions = generate_forecast(
            model_key=request.model,
            horizon=request.horizon,
        )
    except Exception as e:
        logger.error(f"Forecast generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")

    # Fetch cached model accuracy metrics
    accuracy = ModelAccuracy()
    try:
        from database import SessionLocal, ModelMetric
        db = SessionLocal()
        m = db.query(ModelMetric).filter_by(model_name=request.model).first()
        db.close()
        if m:
            accuracy = ModelAccuracy(mae=m.mae, rmse=m.rmse, r2=m.r2, mape=m.mape)
    except Exception:
        pass

    confidence_score = get_forecast_confidence_score(request.model)

    # Persist to DB
    try:
        db = SessionLocal()
        db_req = ForecastRequestDB(model_name=request.model, horizon=request.horizon)
        db.add(db_req)
        db.flush()
        for p in raw_predictions:
            db.add(ForecastResult(
                request_id=db_req.id,
                date=p["date"],
                predicted_aqi=p["predicted_aqi"],
                confidence_lower=p["confidence_lower"],
                confidence_upper=p["confidence_upper"],
                category=p["category"],
            ))
        db.commit()
        db.close()
    except Exception as e:
        logger.warning(f"Failed to persist forecast to DB: {e}")

    predictions = [
        ForecastPoint(
            date=p["date"],
            predicted_aqi=p["predicted_aqi"],
            category=p["category"],
            color=p["color"],
            confidence_lower=p["confidence_lower"],
            confidence_upper=p["confidence_upper"],
        )
        for p in raw_predictions
    ]

    return ForecastResponse(
        model=request.model,
        display_name=DISPLAY_NAMES.get(request.model, request.model),
        horizon=request.horizon,
        predictions=predictions,
        confidence_score=confidence_score,
        model_accuracy=accuracy,
    )

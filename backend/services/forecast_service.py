"""
Forecast Service — generates N-day ahead AQI forecasts for any model.
Uses auto-regressive prediction for multi-step horizons.
Provides confidence intervals based on residual std from test set.
"""
import logging
import numpy as np
import pandas as pd
from datetime import timedelta
from typing import List, Dict, Any, Optional

from .data_loader import DataLoader
from .train_models import ModelTrainer
from .ensemble import EnsembleModel
from .feature_engineering import (
    build_next_day_features, get_feature_columns, POLLUTANTS
)

logger = logging.getLogger(__name__)

AQI_CATEGORIES = [
    (50,  "Good",        "#22c55e"),
    (100, "Satisfactory","#84cc16"),
    (150, "Moderate",    "#f59e0b"),
    (200, "Poor",        "#f97316"),
    (300, "Very Poor",   "#ef4444"),
    (500, "Severe",      "#7c3aed"),
]


def get_aqi_category(aqi: float) -> Dict[str, str]:
    for limit, label, color in AQI_CATEGORIES:
        if aqi <= limit:
            return {"category": label, "color": color}
    return {"category": "Severe", "color": "#7c3aed"}


def _compute_residual_std(model_key: str) -> float:
    """Compute residual std on test set for confidence interval calculation."""
    trainer = ModelTrainer.get_instance()
    try:
        X_test = trainer.X_test
        y_test = trainer.y_test
        if X_test is None:
            return 15.0

        if model_key == "linear":
            X_scaled = trainer.scaler.transform(X_test)
            preds = trainer.get_model("linear").predict(X_scaled)
        elif model_key == "random_forest":
            preds = trainer.get_model("random_forest").predict(X_test)
        elif model_key == "xgboost":
            preds = trainer.get_model("xgboost").predict(X_test)
        elif model_key == "svr":
            X_scaled = trainer.scaler.transform(X_test)
            preds = trainer.get_model("svr").predict(X_scaled)
        elif model_key == "lstm":
            lstm = trainer.get_model("lstm")
            meta = trainer.models.get("lstm_meta", {})
            if meta.get("type") == "tensorflow":
                return 18.0
            X_scaled = trainer.lstm_scaler.transform(X_test)
            preds = lstm.predict(X_scaled)
        elif model_key == "ensemble":
            X_scaled = trainer.scaler.transform(X_test)
            ens = EnsembleModel()
            preds = ens.predict_from_X(X_test, X_scaled)
        else:
            return 15.0

        residuals = y_test - preds
        return float(np.std(residuals))
    except Exception as e:
        logger.warning(f"Could not compute residual std for {model_key}: {e}")
        return 15.0


def generate_forecast(
    model_key: str,
    horizon: int,
) -> List[Dict[str, Any]]:
    """
    Generate `horizon` day ahead forecasts starting from the day after
    the last date in the dataset.

    Returns a list of dicts:
      { date, predicted_aqi, category, color, confidence_lower, confidence_upper }
    """
    trainer = ModelTrainer.get_instance()
    raw_df = DataLoader.get_df().copy()
    last_date = raw_df["Date"].max()

    residual_std = _compute_residual_std(model_key)
    ci_multiplier = 1.96  # 95% confidence interval

    predictions = []

    # Running history buffer (real data + previously predicted rows)
    history = raw_df.copy()

    for step in range(1, horizon + 1):
        target_date = last_date + timedelta(days=step)
        features_df = build_next_day_features(history, target_date)
        feature_cols = get_feature_columns()
        X_single = features_df[feature_cols].values  # shape (1, n_features)

        predicted_aqi = _predict_single(model_key, X_single, target_date, trainer)

        if predicted_aqi is None:
            predicted_aqi = float(raw_df["AQI"].iloc[-30:].mean())

        predicted_aqi = float(np.clip(predicted_aqi, 0, 500))
        cat = get_aqi_category(predicted_aqi)

        lower = float(np.clip(predicted_aqi - ci_multiplier * residual_std, 0, 500))
        upper = float(np.clip(predicted_aqi + ci_multiplier * residual_std, 0, 500))

        predictions.append({
            "date": target_date.strftime("%Y-%m-%d"),
            "predicted_aqi": round(predicted_aqi, 1),
            "category": cat["category"],
            "color": cat["color"],
            "confidence_lower": round(lower, 1),
            "confidence_upper": round(upper, 1),
        })

        # Append predicted row to history for next step's feature computation
        new_row = history.iloc[-1].copy()
        new_row["Date"] = target_date
        new_row["AQI"] = predicted_aqi
        # Pollutants stay at last known value (simplification)
        history = pd.concat(
            [history, pd.DataFrame([new_row])], ignore_index=True
        )

    return predictions


def _predict_single(
    model_key: str,
    X: np.ndarray,
    date: pd.Timestamp,
    trainer: ModelTrainer,
) -> Optional[float]:
    """Predict a single step for the given model."""
    try:
        if model_key == "linear":
            X_scaled = trainer.scaler.transform(X)
            return float(trainer.get_model("linear").predict(X_scaled)[0])

        elif model_key == "random_forest":
            return float(trainer.get_model("random_forest").predict(X)[0])

        elif model_key == "xgboost":
            return float(trainer.get_model("xgboost").predict(X)[0])

        elif model_key == "svr":
            X_scaled = trainer.scaler.transform(X)
            return float(trainer.get_model("svr").predict(X_scaled)[0])

        elif model_key == "lstm":
            lstm = trainer.get_model("lstm")
            meta = trainer.models.get("lstm_meta", {})
            if meta.get("type") == "tensorflow":
                # Use last WINDOW days of AQI
                WINDOW = meta.get("window", 30)
                raw_df = DataLoader.get_df()
                aqi_vals = raw_df["AQI"].values[-WINDOW:].reshape(-1, 1)
                aqi_scaled = trainer.lstm_scaler.transform(aqi_vals)
                X_seq = aqi_scaled.reshape(1, WINDOW, 1)
                pred_scaled = lstm.predict(X_seq, verbose=0)
                return float(trainer.lstm_scaler.inverse_transform(pred_scaled)[0, 0])
            else:
                # MLPRegressor path
                X_scaled = trainer.lstm_scaler.transform(X)
                return float(lstm.predict(X_scaled)[0])

        elif model_key == "ensemble":
            X_scaled = trainer.scaler.transform(X)
            ens = EnsembleModel()
            result = ens.predict_dates(pd.Series([date]), X, X_scaled)
            return float(result[0]) if result is not None else None

        else:
            logger.warning(f"Unknown model key: {model_key}")
            return None

    except Exception as e:
        logger.error(f"Prediction failed for {model_key}: {e}")
        return None


def get_forecast_confidence_score(model_key: str) -> float:
    """
    Returns a 0-1 confidence score based on R² from cached metrics.
    Falls back to 0.75 if not available.
    """
    try:
        from database import SessionLocal, ModelMetric
        db = SessionLocal()
        record = db.query(ModelMetric).filter_by(model_name=model_key).first()
        db.close()
        if record and record.r2 is not None:
            return round(max(0.0, min(1.0, record.r2)), 3)
    except Exception:
        pass
    return 0.75

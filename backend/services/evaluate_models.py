"""
Model Evaluation — computes MAE, RMSE, R², MAPE for each trained model
and persists results to the SQLite database.
"""
import time
import logging
import numpy as np
from typing import Dict, Any, List
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from .train_models import ModelTrainer
from .feature_engineering import get_feature_columns, POLLUTANTS
from database import SessionLocal, ModelMetric

logger = logging.getLogger(__name__)

DISPLAY_NAMES = {
    "linear": "Linear Regression",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "svr": "Support Vector Regressor",
    "lstm": "LSTM / Neural Net",
    "ensemble": "Ensemble",
}


def mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Mean Absolute Percentage Error — avoids division by zero."""
    mask = y_true != 0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
        "mape": round(mape(y_true, y_pred), 4),
    }


def evaluate_all_models() -> List[Dict[str, Any]]:
    """
    Evaluate all available models on the test split.
    Reads from ModelTrainer singleton.
    Returns list of metric dicts.
    """
    trainer = ModelTrainer.get_instance()
    results = []

    # Ensure test data is available
    if trainer.X_test is None or trainer.y_test is None:
        trainer._prepare_data()

    X_test = trainer.X_test
    y_test = trainer.y_test
    X_test_scaled = trainer.scaler.transform(X_test)
    test_df = trainer.test_df

    model_keys = [
        ("linear", X_test_scaled),
        ("random_forest", X_test),
        ("xgboost", X_test),
        ("svr", X_test_scaled),
    ]

    for key, X in model_keys:
        model = trainer.get_model(key)
        if model is None:
            continue
        y_pred = model.predict(X)
        metrics = compute_metrics(y_test, y_pred)
        training_time = getattr(model, "_training_time", None)

        # Feature importance
        fi = None
        if key == "random_forest":
            fi = dict(zip(get_feature_columns(), model.feature_importances_.tolist()))
        elif key == "xgboost":
            fi = dict(zip(get_feature_columns(), model.feature_importances_.tolist()))

        results.append({
            "model": key,
            "display_name": DISPLAY_NAMES[key],
            **metrics,
            "training_time": round(training_time, 2) if training_time else None,
            "feature_importance": fi,
        })



    # LSTM / MLP evaluation
    lstm_model = trainer.get_model("lstm")
    lstm_meta = trainer.models.get("lstm_meta", {})
    if lstm_model is not None:
        try:
            lstm_type = lstm_meta.get("type", "mlp")
            if lstm_type == "tensorflow":
                WINDOW = lstm_meta.get("window", 30)
                from services.data_loader import DataLoader
                raw_df = DataLoader.get_df()
                aqi_vals = raw_df["AQI"].values.reshape(-1, 1)
                aqi_scaled = trainer.lstm_scaler.transform(aqi_vals)
                n_train = int(len(aqi_scaled) * 0.80)
                sequences, labels = [], []
                for i in range(n_train, len(aqi_scaled)):
                    if i >= WINDOW:
                        sequences.append(aqi_scaled[i - WINDOW:i, 0])
                        labels.append(aqi_vals[i, 0])
                if sequences:
                    X_seq = np.array(sequences).reshape(-1, WINDOW, 1)
                    y_pred_seq = lstm_model.predict(X_seq, verbose=0).flatten()
                    y_pred_seq = trainer.lstm_scaler.inverse_transform(
                        y_pred_seq.reshape(-1, 1)
                    ).flatten()
                    y_true_seq = np.array(labels)
                    metrics = compute_metrics(y_true_seq, y_pred_seq)
                    results.append({
                        "model": "lstm",
                        "display_name": DISPLAY_NAMES["lstm"],
                        **metrics,
                        "training_time": lstm_meta.get("time"),
                        "feature_importance": None,
                    })
            else:
                # MLPRegressor path
                lstm_scaler = trainer.lstm_scaler
                X_scaled = lstm_scaler.transform(X_test)
                y_pred_m = lstm_model.predict(X_scaled)
                tt = getattr(lstm_model, "_training_time", None)
                metrics = compute_metrics(y_test, y_pred_m)
                results.append({
                    "model": "lstm",
                    "display_name": DISPLAY_NAMES["lstm"],
                    **metrics,
                    "training_time": round(tt, 2) if tt else None,
                    "feature_importance": None,
                })
        except Exception as e:
            logger.warning(f"LSTM evaluation failed: {e}")

    # Ensemble evaluation (using available tabular models)
    try:
        from .ensemble import EnsembleModel
        ens = EnsembleModel()
        y_pred_ens = ens.predict_from_X(X_test, X_test_scaled, test_df)
        if y_pred_ens is not None and len(y_pred_ens) == len(y_test):
            metrics = compute_metrics(y_test, y_pred_ens)
            results.append({
                "model": "ensemble",
                "display_name": DISPLAY_NAMES["ensemble"],
                **metrics,
                "training_time": None,
                "feature_importance": None,
            })
    except Exception as e:
        logger.warning(f"Ensemble evaluation failed: {e}")

    # Persist to DB
    _persist_metrics(results)
    return results


def _persist_metrics(results: List[Dict[str, Any]]):
    db = SessionLocal()
    try:
        for r in results:
            existing = db.query(ModelMetric).filter_by(model_name=r["model"]).first()
            if existing:
                existing.mae = r["mae"]
                existing.rmse = r["rmse"]
                existing.r2 = r["r2"]
                existing.mape = r["mape"]
                existing.training_time_seconds = r.get("training_time")
                existing.feature_importance = r.get("feature_importance")
            else:
                record = ModelMetric(
                    model_name=r["model"],
                    mae=r["mae"],
                    rmse=r["rmse"],
                    r2=r["r2"],
                    mape=r["mape"],
                    training_time_seconds=r.get("training_time"),
                    feature_importance=r.get("feature_importance"),
                )
                db.add(record)
        db.commit()
        logger.info("Model metrics persisted to database.")
    except Exception as e:
        logger.error(f"Failed to persist metrics: {e}")
        db.rollback()
    finally:
        db.close()


def get_cached_metrics() -> List[Dict[str, Any]]:
    """Read model metrics from DB without re-evaluating."""
    db = SessionLocal()
    try:
        records = db.query(ModelMetric).all()
        return [
            {
                "model": r.model_name,
                "display_name": DISPLAY_NAMES.get(r.model_name, r.model_name),
                "mae": r.mae,
                "rmse": r.rmse,
                "r2": r.r2,
                "mape": r.mape,
                "training_time": r.training_time_seconds,
                "feature_importance": r.feature_importance,
            }
            for r in records
        ]
    finally:
        db.close()

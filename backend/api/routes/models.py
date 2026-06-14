"""
Models Info API — GET /api/models
Returns metadata for all models including availability, feature importance.
"""
import logging
from fastapi import APIRouter
from api.schemas import ModelInfo
from services.train_models import ModelTrainer

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Models"])

MODEL_DESCRIPTIONS = {
    "linear": (
        "Linear Regression",
        "linear",
        "A simple baseline model using ordinary least squares regression on engineered features. "
        "Fast to train and interpretable, but limited in capturing non-linear AQI patterns.",
    ),
    "random_forest": (
        "Random Forest",
        "tree_ensemble",
        "An ensemble of decision trees using bagging. Robust to overfitting, "
        "handles non-linear relationships well, and provides reliable feature importance scores.",
    ),
    "xgboost": (
        "XGBoost",
        "gradient_boosting",
        "Extreme Gradient Boosting — the gold standard for tabular forecasting. "
        "Uses sequential tree building with gradient descent, typically achieving the best accuracy.",
    ),
    "svr": (
        "Support Vector Regressor",
        "support_vector",
        "A robust regression method that finds the optimal hyperplane to predict continuous values, "
        "handling non-linear relationships efficiently.",
    ),
    "lstm": (
        "LSTM / Neural Net",
        "deep_learning",
        "Long Short-Term Memory neural network for sequential data, or MLP surrogate if TensorFlow "
        "is not installed. Captures long-range temporal dependencies in AQI patterns.",
    ),
    "ensemble": (
        "Ensemble",
        "ensemble",
        "Weighted combination: XGBoost (60%) + Random Forest (40%). "
        "Combines strengths of multiple model families for the most robust forecasts.",
    ),
}


@router.get("/models", response_model=list[ModelInfo])
def get_models():
    trainer = ModelTrainer.get_instance()

    result = []
    for key, (display_name, model_type, description) in MODEL_DESCRIPTIONS.items():
        if key == "ensemble":
            available = bool(trainer.get_model("xgboost") or trainer.get_model("random_forest"))

        else:
            available = trainer.get_model(key) is not None

        fi = None
        if key in ("random_forest", "xgboost"):
            model = trainer.get_model(key)
            if model is not None and hasattr(model, "feature_importances_"):
                from services.feature_engineering import get_feature_columns
                fi = dict(zip(get_feature_columns(), model.feature_importances_.tolist()))

        result.append(ModelInfo(
            key=key,
            display_name=display_name,
            description=description,
            available=available,
            model_type=model_type,
            feature_importance=fi,
        ))
    return result

"""
Weighted Ensemble Model.
Combines: XGBoost (60%), Random Forest (40%).
"""
import logging
import numpy as np
import pandas as pd
from typing import Optional

from .train_models import ModelTrainer

logger = logging.getLogger(__name__)

# Default ensemble weights — must sum to 1.0
DEFAULT_WEIGHTS = {
    "xgboost": 0.45,
    "random_forest": 0.35,
    "linear": 0.20,
}


class EnsembleModel:
    """
    Weighted linear combination of available tabular models.
    Automatically adjusts weights if some models are unavailable.
    """

    def __init__(self, weights: Optional[dict] = None):
        self.weights = weights or DEFAULT_WEIGHTS
        self.trainer = ModelTrainer.get_instance()

    def _get_available_weights(self) -> dict:
        """Return normalised weights for available models only."""
        available = {}
        for name, w in self.weights.items():
            model = self.trainer.get_model(name)
            if model is not None:
                available[name] = w
        total = sum(available.values())
        if total == 0:
            return {}
        return {k: v / total for k, v in available.items()}

    def predict_from_X(
        self,
        X_raw: np.ndarray,
        X_scaled: np.ndarray,
        df_context: Optional[pd.DataFrame] = None,
    ) -> Optional[np.ndarray]:
        """
        Predict using weighted ensemble on tabular feature arrays.
        X_raw: unscaled features (for RF/XGB)
        X_scaled: scaled features (for Linear)
        """
        weights = self._get_available_weights()
        if not weights:
            return None

        weighted_preds = np.zeros(len(X_raw))
        total_weight = 0.0

        for name, w in weights.items():
            model = self.trainer.get_model(name)
            if model is None:
                continue
            if name == "linear":
                preds = model.predict(X_scaled)
            else:
                preds = model.predict(X_raw)
            weighted_preds += w * preds
            total_weight += w

        if total_weight == 0:
            return None
        return weighted_preds / total_weight if total_weight != 1.0 else weighted_preds

    def predict_dates(
        self, dates: pd.Series, X_raw: np.ndarray, X_scaled: np.ndarray
    ) -> Optional[np.ndarray]:
        """Predict with ensemble for a series of dates."""
        weights = self._get_available_weights()
        if not weights:
            return None

        weighted_preds = np.zeros(len(X_raw))
        total_weight = 0.0

        for name, w in weights.items():
            model = self.trainer.get_model(name)
            if model is None:
                continue
            try:
                if name == "linear":
                    preds = model.predict(X_scaled)
                else:
                    preds = model.predict(X_raw)
                weighted_preds += w * preds
                total_weight += w
            except Exception as e:
                logger.warning(f"Ensemble: model {name} prediction failed: {e}")

        return weighted_preds / total_weight if total_weight > 0 else None

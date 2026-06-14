"""
Model Training Pipeline.
Trains: Linear Regression, Random Forest, XGBoost, LSTM (optional).
Uses time-based 80/20 train-test split. Saves models to disk.
Singleton ModelTrainer loads from disk on subsequent runs.
"""
import os
import time
import logging
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
import xgboost as xgb

from .data_loader import DataLoader
from .feature_engineering import (
    create_features, prepare_xy, get_feature_columns, POLLUTANTS
)

logger = logging.getLogger(__name__)

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_PATHS = {
    "linear": os.path.join(MODELS_DIR, "linear.pkl"),
    "random_forest": os.path.join(MODELS_DIR, "random_forest.pkl"),
    "xgboost": os.path.join(MODELS_DIR, "xgboost.pkl"),
    "svr": os.path.join(MODELS_DIR, "svr.pkl"),
    "lstm": os.path.join(MODELS_DIR, "lstm.pkl"),  # MLPRegressor fallback
    "scaler": os.path.join(MODELS_DIR, "scaler.pkl"),
    "lstm_scaler": os.path.join(MODELS_DIR, "lstm_scaler.pkl"),
}

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.callbacks import EarlyStopping
    HAS_TF = True
except ImportError:
    HAS_TF = False
    logger.info("TensorFlow not found. Using MLPRegressor as LSTM substitute.")


class ModelTrainer:
    """Singleton that manages training and persistence of all models."""

    _instance: Optional["ModelTrainer"] = None

    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.scaler: Optional[StandardScaler] = None
        self.lstm_scaler: Optional[StandardScaler] = None
        self.train_df: Optional[pd.DataFrame] = None
        self.test_df: Optional[pd.DataFrame] = None
        self.X_train = None
        self.y_train = None
        self.X_test = None
        self.y_test = None

    @classmethod
    def get_instance(cls) -> "ModelTrainer":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def load_or_train(self):
        """Load models from disk if they exist, otherwise train."""
        all_exist = all(
            os.path.exists(MODEL_PATHS[k])
            for k in ["linear", "random_forest", "xgboost", "svr", "scaler"]
        )
        if all_exist:
            logger.info("Loading pre-trained models from disk...")
            self._load_models()
        else:
            logger.info("Training models from scratch (first run)...")
            self._prepare_data()
            self._train_all()

    def _prepare_data(self):
        """Load + engineer features, perform time-based 80/20 split."""
        raw_df = DataLoader.get_df()
        eng_df = create_features(raw_df)

        split_idx = int(len(eng_df) * 0.80)
        self.train_df = eng_df.iloc[:split_idx].copy()
        self.test_df = eng_df.iloc[split_idx:].copy()

        self.X_train, self.y_train = prepare_xy(self.train_df)
        self.X_test, self.y_test = prepare_xy(self.test_df)

        self.scaler = StandardScaler()
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)

    def _train_all(self):
        self._train_linear()
        self._train_random_forest()
        self._train_xgboost()
        self._train_svr()
        self._train_lstm()
        # Save scaler
        joblib.dump(self.scaler, MODEL_PATHS["scaler"])
        logger.info("All models trained and saved.")

    def _train_linear(self):
        logger.info("Training Linear Regression...")
        t0 = time.time()
        model = LinearRegression()
        model.fit(self.X_train_scaled, self.y_train)
        model._training_time = time.time() - t0
        joblib.dump(model, MODEL_PATHS["linear"])
        self.models["linear"] = model
        logger.info(f"Linear Regression done in {model._training_time:.2f}s")

    def _train_random_forest(self):
        logger.info("Training Random Forest (with RandomizedSearchCV)...")
        t0 = time.time()
        param_grid = {
            "n_estimators": [100, 200, 300],
            "max_depth": [None, 10, 20, 30],
            "min_samples_split": [2, 5, 10],
            "min_samples_leaf": [1, 2, 4],
        }
        base_rf = RandomForestRegressor(random_state=42, n_jobs=-1)
        search = RandomizedSearchCV(
            base_rf, param_grid, n_iter=15, cv=3,
            scoring="neg_mean_absolute_error", random_state=42, n_jobs=-1
        )
        search.fit(self.X_train, self.y_train)
        model = search.best_estimator_
        model._training_time = time.time() - t0
        joblib.dump(model, MODEL_PATHS["random_forest"])
        self.models["random_forest"] = model
        logger.info(f"Random Forest done in {model._training_time:.2f}s — best params: {search.best_params_}")

    def _train_xgboost(self):
        logger.info("Training XGBoost...")
        t0 = time.time()
        model = xgb.XGBRegressor(
            n_estimators=500,
            learning_rate=0.05,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=3,
            gamma=0.1,
            reg_alpha=0.1,
            reg_lambda=1.0,
            random_state=42,
            n_jobs=-1,
            verbosity=0,
            early_stopping_rounds=50,
            eval_metric="mae",
        )
        model.fit(
            self.X_train, self.y_train,
            eval_set=[(self.X_test, self.y_test)],
            verbose=False,
        )
        model._training_time = time.time() - t0
        joblib.dump(model, MODEL_PATHS["xgboost"])
        self.models["xgboost"] = model
        logger.info(f"XGBoost done in {model._training_time:.2f}s")

    def _train_svr(self):
        logger.info("Training Support Vector Regressor...")
        t0 = time.time()
        model = SVR(kernel='rbf', C=1000, gamma='scale', epsilon=0.5)
        model.fit(self.X_train_scaled, self.y_train)
        model._training_time = time.time() - t0
        joblib.dump(model, MODEL_PATHS["svr"])
        self.models["svr"] = model
        logger.info(f"SVR done in {model._training_time:.2f}s")

    def _train_lstm(self):
        """Train LSTM (TensorFlow) or fall back to MLPRegressor."""
        if HAS_TF:
            self._train_lstm_tf()
        else:
            self._train_lstm_mlp()

    def _train_lstm_tf(self):
        logger.info("Training LSTM (TensorFlow)...")
        t0 = time.time()
        WINDOW = 30
        raw_df = DataLoader.get_df()
        aqi_values = raw_df["AQI"].values.reshape(-1, 1)

        self.lstm_scaler = StandardScaler()
        aqi_scaled = self.lstm_scaler.fit_transform(aqi_values)

        n_train = int(len(aqi_scaled) * 0.80)

        def make_sequences(arr, window):
            X, y = [], []
            for i in range(window, len(arr)):
                X.append(arr[i - window:i, 0])
                y.append(arr[i, 0])
            return np.array(X), np.array(y)

        train_scaled = aqi_scaled[:n_train + WINDOW]
        X_seq, y_seq = make_sequences(train_scaled, WINDOW)
        X_seq = X_seq.reshape(X_seq.shape[0], X_seq.shape[1], 1)

        model = Sequential([
            LSTM(64, return_sequences=True, input_shape=(WINDOW, 1)),
            Dropout(0.2),
            LSTM(32),
            Dropout(0.2),
            Dense(16, activation="relu"),
            Dense(1),
        ])
        model.compile(optimizer="adam", loss="mse", metrics=["mae"])
        es = EarlyStopping(monitor="val_loss", patience=10, restore_best_weights=True)
        model.fit(
            X_seq, y_seq,
            epochs=50, batch_size=32, validation_split=0.1,
            callbacks=[es], verbose=0
        )
        training_time = time.time() - t0
        model.save(os.path.join(MODELS_DIR, "lstm_tf.h5"))
        joblib.dump(self.lstm_scaler, MODEL_PATHS["lstm_scaler"])
        # Save a marker
        joblib.dump({"type": "tensorflow", "window": WINDOW, "time": training_time}, MODEL_PATHS["lstm"])
        self.models["lstm"] = model
        self.models["lstm_meta"] = {"type": "tensorflow", "window": WINDOW}
        logger.info(f"LSTM (TF) done in {training_time:.2f}s")

    def _train_lstm_mlp(self):
        """Fallback: MLPRegressor (sklearn) as LSTM surrogate."""
        logger.info("Training MLP (LSTM surrogate, sklearn)...")
        t0 = time.time()
        from sklearn.neural_network import MLPRegressor

        self.lstm_scaler = StandardScaler()
        X_scaled = self.lstm_scaler.fit_transform(self.X_train)
        X_test_scaled = self.lstm_scaler.transform(self.X_test)

        model = MLPRegressor(
            hidden_layer_sizes=(128, 64, 32),
            activation="relu",
            max_iter=300,
            early_stopping=True,
            validation_fraction=0.1,
            random_state=42,
            learning_rate_init=0.001,
        )
        model.fit(X_scaled, self.y_train)
        training_time = time.time() - t0
        model._training_time = training_time
        joblib.dump(model, MODEL_PATHS["lstm"])
        joblib.dump(self.lstm_scaler, MODEL_PATHS["lstm_scaler"])
        self.models["lstm"] = model
        self.models["lstm_meta"] = {"type": "mlp", "window": 0}
        logger.info(f"MLP surrogate done in {training_time:.2f}s")

    def _load_models(self):
        """Load all saved models from disk."""
        if os.path.exists(MODEL_PATHS["linear"]):
            self.models["linear"] = joblib.load(MODEL_PATHS["linear"])
        if os.path.exists(MODEL_PATHS["random_forest"]):
            self.models["random_forest"] = joblib.load(MODEL_PATHS["random_forest"])
        if os.path.exists(MODEL_PATHS["xgboost"]):
            self.models["xgboost"] = joblib.load(MODEL_PATHS["xgboost"])
        if os.path.exists(MODEL_PATHS["svr"]):
            self.models["svr"] = joblib.load(MODEL_PATHS["svr"])
        if os.path.exists(MODEL_PATHS["lstm"]):
            lstm_meta = joblib.load(MODEL_PATHS["lstm"])
            if isinstance(lstm_meta, dict) and lstm_meta.get("type") == "tensorflow" and HAS_TF:
                try:
                    import tensorflow as tf
                    lstm_path = os.path.join(MODELS_DIR, "lstm_tf.h5")
                    self.models["lstm"] = tf.keras.models.load_model(lstm_path)
                    self.models["lstm_meta"] = lstm_meta
                except Exception as e:
                    logger.warning(f"Failed to load TF LSTM: {e}")
            else:
                self.models["lstm"] = lstm_meta if not isinstance(lstm_meta, dict) else None
                if os.path.exists(MODEL_PATHS["lstm"]) and not isinstance(joblib.load(MODEL_PATHS["lstm"]), dict):
                    self.models["lstm"] = joblib.load(MODEL_PATHS["lstm"])
                self.models["lstm_meta"] = {"type": "mlp", "window": 0}

        if os.path.exists(MODEL_PATHS["scaler"]):
            self.scaler = joblib.load(MODEL_PATHS["scaler"])
        if os.path.exists(MODEL_PATHS["lstm_scaler"]):
            self.lstm_scaler = joblib.load(MODEL_PATHS["lstm_scaler"])

        # Rebuild train/test splits for metrics computation
        self._prepare_data()
        logger.info(f"Loaded models: {list(self.models.keys())}")

    def get_model(self, name: str):
        return self.models.get(name)

    def get_feature_columns(self):
        return get_feature_columns()

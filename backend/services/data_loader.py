"""
DataLoader — singleton that reads the Bangalore AQI CSV
and caches it in memory. Searches multiple paths relative to this file.
"""
import os
import logging
import pandas as pd
from typing import Optional

logger = logging.getLogger(__name__)

# Candidate paths for the dataset (relative to this file's directory)
base_dir = os.path.dirname(__file__)

_CANDIDATE_PATHS = [
    "data/Bangalore_Real_AQI.csv",
    os.path.join(base_dir, "..", "data", "Bangalore_Real_AQI.csv")
]


class DataLoader:
    """Singleton data loader with in-memory caching."""

    _instance: Optional["DataLoader"] = None
    _df: Optional[pd.DataFrame] = None

    def __init__(self):
        self._df = self._load()

    @classmethod
    def get_instance(cls) -> "DataLoader":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def get_df(cls) -> pd.DataFrame:
        return cls.get_instance()._df

    def _load(self) -> pd.DataFrame:
        csv_path = self._find_csv()
        logger.info(f"Loading dataset from: {csv_path}")
        df = pd.read_csv(csv_path, parse_dates=["Date"])
        df = df.sort_values("Date").reset_index(drop=True)
        logger.info(f"Dataset loaded: {len(df)} rows, {df['Date'].min().date()} to {df['Date'].max().date()}")
        return df

    def _find_csv(self) -> str:
        for path in _CANDIDATE_PATHS:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                return normalized
        raise FileNotFoundError(
            "Bangalore AQI CSV not found. "
            f"Searched: {[os.path.normpath(p) for p in _CANDIDATE_PATHS]}"
        )

    def get_statistics(self) -> dict:
        """Return descriptive stats for all numeric columns."""
        df = self._df
        stats = {}
        for col in ["AQI", "PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]:
            stats[col] = {
                "mean": round(df[col].mean(), 2),
                "median": round(df[col].median(), 2),
                "std": round(df[col].std(), 2),
                "min": round(df[col].min(), 2),
                "max": round(df[col].max(), 2),
                "q25": round(df[col].quantile(0.25), 2),
                "q75": round(df[col].quantile(0.75), 2),
            }
        return stats

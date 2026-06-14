"""
Feature Engineering for AQI forecasting.
Generates lag features, rolling stats, calendar features, and pollutant lags.
All rolling/lag features use .shift(1) to prevent data leakage.
"""
import pandas as pd
import numpy as np
from typing import List

POLLUTANTS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]

LAG_DAYS = [1, 3, 7, 14, 30]
ROLLING_WINDOWS = [7, 14, 30]
STD_WINDOWS = [7, 30]

# Season mapping (India): 0=Winter, 1=Summer, 2=Monsoon, 3=Post-monsoon
SEASON_MAP = {
    12: 0, 1: 0, 2: 0,
    3: 1, 4: 1, 5: 1,
    6: 2, 7: 2, 8: 2, 9: 2,
    10: 3, 11: 3,
}


def get_feature_columns() -> List[str]:
    """Return the ordered list of feature column names."""
    cols = []
    for lag in LAG_DAYS:
        cols.append(f"AQI_lag_{lag}")
    for w in ROLLING_WINDOWS:
        cols.append(f"AQI_rolling_mean_{w}")
    for w in STD_WINDOWS:
        cols.append(f"AQI_rolling_std_{w}")
    for p in POLLUTANTS:
        cols.append(f"{p}_lag_1")
    cols += ["month", "quarter", "day_of_week", "week_of_year", "year", "season"]
    return cols


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer all features from the raw AQI dataframe.
    Drops NaN rows created by lag/rolling operations.
    """
    df = df.copy().sort_values("Date").reset_index(drop=True)

    # AQI lag features
    for lag in LAG_DAYS:
        df[f"AQI_lag_{lag}"] = df["AQI"].shift(lag)

    # AQI rolling mean (shifted by 1 to avoid leakage)
    shifted_aqi = df["AQI"].shift(1)
    for w in ROLLING_WINDOWS:
        df[f"AQI_rolling_mean_{w}"] = shifted_aqi.rolling(w).mean()

    # AQI rolling std
    for w in STD_WINDOWS:
        df[f"AQI_rolling_std_{w}"] = shifted_aqi.rolling(w).std()

    # Pollutant lag_1
    for p in POLLUTANTS:
        if p in df.columns:
            df[f"{p}_lag_1"] = df[p].shift(1)

    # Calendar features
    df["month"] = df["Date"].dt.month
    df["quarter"] = df["Date"].dt.quarter
    df["day_of_week"] = df["Date"].dt.dayofweek
    df["week_of_year"] = df["Date"].dt.isocalendar().week.astype(int)
    df["year"] = df["Date"].dt.year
    df["season"] = df["month"].map(SEASON_MAP)

    df = df.dropna().reset_index(drop=True)
    return df


def prepare_xy(df_engineered: pd.DataFrame):
    """Return X (features) and y (target AQI) arrays."""
    feature_cols = get_feature_columns()
    X = df_engineered[feature_cols].values
    y = df_engineered["AQI"].values
    return X, y


def build_next_day_features(history_df: pd.DataFrame, target_date: pd.Timestamp) -> pd.DataFrame:
    """
    Given a history dataframe (real + previously predicted rows),
    compute features for `target_date`.
    Returns a single-row DataFrame ready for model.predict().
    """
    history_df = history_df.sort_values("Date").reset_index(drop=True)
    last_idx = len(history_df) - 1

    row = {"Date": target_date}

    # AQI lags
    for lag in LAG_DAYS:
        idx = last_idx - (lag - 1)
        row[f"AQI_lag_{lag}"] = history_df["AQI"].iloc[idx] if idx >= 0 else np.nan

    # Rolling mean / std (use all available history up to & including last row)
    aqi_series = history_df["AQI"]
    for w in ROLLING_WINDOWS:
        row[f"AQI_rolling_mean_{w}"] = aqi_series.tail(w).mean()
    for w in STD_WINDOWS:
        std_val = aqi_series.tail(w).std()
        row[f"AQI_rolling_std_{w}"] = std_val if not np.isnan(std_val) else 0.0

    # Pollutant lags (use last actual row — conservative approach)
    last_real = history_df.iloc[-1]
    for p in POLLUTANTS:
        if p in history_df.columns:
            row[f"{p}_lag_1"] = last_real[p]
        else:
            row[f"{p}_lag_1"] = 0.0

    # Calendar
    row["month"] = target_date.month
    row["quarter"] = target_date.quarter
    row["day_of_week"] = target_date.dayofweek
    row["week_of_year"] = target_date.isocalendar()[1]
    row["year"] = target_date.year
    row["season"] = SEASON_MAP.get(target_date.month, 0)

    return pd.DataFrame([row])

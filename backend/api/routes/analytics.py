"""
Analytics API — GET /api/analytics
Returns: historical trend, pollutant trends, correlation matrix,
         seasonal stats, year-over-year data.
"""
import logging
from calendar import month_abbr
import numpy as np
import pandas as pd
from fastapi import APIRouter

from api.schemas import (
    AnalyticsResponse, TrendDataPoint, PollutantTrendPoint,
    CorrelationCell, SeasonStat, YoYPoint,
)
from services.data_loader import DataLoader
from services.forecast_service import get_aqi_category

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Analytics"])

POLLUTANTS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]
SEASON_LABELS = {0: "Winter", 1: "Summer", 2: "Monsoon", 3: "Post-Monsoon"}
SEASON_MAP = {12: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1,
              6: 2, 7: 2, 8: 2, 9: 2, 10: 3, 11: 3}
MONTH_NAMES = [month_abbr[i] for i in range(1, 13)]


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics():
    df = DataLoader.get_df().copy()
    df["month"] = df["Date"].dt.month
    df["year"] = df["Date"].dt.year
    df["season"] = df["month"].map(SEASON_MAP)

    # ── 1. Historical trend (monthly avg for cleaner chart) ─────────────────
    monthly_trend = (
        df.set_index("Date")
        .resample("MS")
        .mean(numeric_only=True)
        .reset_index()
    )
    historical_trend = [
        TrendDataPoint(
            date=row["Date"].strftime("%Y-%m-%d"),
            aqi=round(float(row["AQI"]), 1),
            **get_aqi_category(row["AQI"]),
        )
        for _, row in monthly_trend.iterrows()
    ]

    # ── 2. Pollutant trends (monthly avg per pollutant) ──────────────────────
    pollutant_trends = {}
    for p in POLLUTANTS:
        if p not in df.columns:
            continue
        p_monthly = (
            df.set_index("Date")[[p]]
            .resample("MS")
            .mean()
            .reset_index()
        )
        pollutant_trends[p] = [
            PollutantTrendPoint(
                date=row["Date"].strftime("%Y-%m-%d"),
                value=round(float(row[p]), 2),
            )
            for _, row in p_monthly.iterrows()
        ]

    # ── 3. Correlation matrix ────────────────────────────────────────────────
    numeric_cols = ["AQI"] + POLLUTANTS
    corr = df[numeric_cols].corr()
    correlation_matrix = [
        CorrelationCell(col1=c1, col2=c2, value=round(float(corr.loc[c1, c2]), 3))
        for c1 in numeric_cols
        for c2 in numeric_cols
    ]

    # ── 4. Seasonal stats ────────────────────────────────────────────────────
    seasonal = df.groupby("season")["AQI"].agg(["mean", "max", "min", "count"]).reset_index()
    seasonal_stats = [
        SeasonStat(
            season=SEASON_LABELS.get(int(row["season"]), "Unknown"),
            avg_aqi=round(float(row["mean"]), 1),
            max_aqi=round(float(row["max"]), 1),
            min_aqi=round(float(row["min"]), 1),
            count=int(row["count"]),
        )
        for _, row in seasonal.iterrows()
    ]

    # ── 5. Year-over-Year monthly data ───────────────────────────────────────
    yoy_raw = df.groupby(["year", "month"])["AQI"].mean().reset_index()
    yoy_data = [
        YoYPoint(
            year=int(row["year"]),
            month=int(row["month"]),
            month_name=MONTH_NAMES[int(row["month"]) - 1],
            avg_aqi=round(float(row["AQI"]), 1),
        )
        for _, row in yoy_raw.iterrows()
    ]

    # ── 6. Monthly pollutant averages (12 months across all years) ───────────
    monthly_pollutant = df.groupby("month")[POLLUTANTS].mean()
    monthly_pollutant_avg = {
        p: [round(float(monthly_pollutant.loc[m, p]), 2) for m in range(1, 13)]
        for p in POLLUTANTS
        if p in monthly_pollutant.columns
    }

    return AnalyticsResponse(
        historical_trend=historical_trend,
        pollutant_trends=pollutant_trends,
        correlation_matrix=correlation_matrix,
        seasonal_stats=seasonal_stats,
        yoy_data=yoy_data,
        monthly_pollutant_avg=monthly_pollutant_avg,
    )

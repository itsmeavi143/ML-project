"""
Pydantic schemas for all API request/response models.
"""
from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ─── Shared ──────────────────────────────────────────────────────────────────

class AQICategoryInfo(BaseModel):
    category: str
    color: str


# ─── Dashboard ───────────────────────────────────────────────────────────────

class DashboardKPIs(BaseModel):
    latest_aqi: float
    latest_date: str
    latest_category: str
    latest_color: str
    avg_aqi: float
    max_aqi: float
    max_aqi_date: str
    min_aqi: float
    min_aqi_date: str
    total_records: int
    date_range: str
    yoy_change: Optional[float] = None  # % change from previous year avg


class TrendDataPoint(BaseModel):
    date: str
    aqi: float
    category: str
    color: str


class MonthlyDataPoint(BaseModel):
    month: str
    month_num: int
    avg_aqi: float
    max_aqi: float
    min_aqi: float


class AnnualDataPoint(BaseModel):
    year: int
    avg_aqi: float
    max_aqi: float
    min_aqi: float


class DashboardResponse(BaseModel):
    kpis: DashboardKPIs
    trend_data: List[TrendDataPoint]
    monthly_data: List[MonthlyDataPoint]
    annual_data: List[AnnualDataPoint]


# ─── Forecast ────────────────────────────────────────────────────────────────

class ForecastRequest(BaseModel):
    model: str = Field(..., description="Model key: linear|random_forest|xgboost|lstm|ensemble")
    horizon: int = Field(..., ge=1, le=30, description="Forecast horizon in days (1–30)")


class ForecastPoint(BaseModel):
    date: str
    predicted_aqi: float
    category: str
    color: str
    confidence_lower: float
    confidence_upper: float


class ModelAccuracy(BaseModel):
    mae: Optional[float] = None
    rmse: Optional[float] = None
    r2: Optional[float] = None
    mape: Optional[float] = None


class ForecastResponse(BaseModel):
    model: str
    display_name: str
    horizon: int
    predictions: List[ForecastPoint]
    confidence_score: float
    model_accuracy: ModelAccuracy


# ─── Model Comparison ────────────────────────────────────────────────────────

class ModelMetricsRow(BaseModel):
    model: str
    display_name: str
    mae: Optional[float]
    rmse: Optional[float]
    r2: Optional[float]
    mape: Optional[float]
    training_time: Optional[float]
    feature_importance: Optional[Dict[str, float]] = None


class ComparisonChartData(BaseModel):
    labels: List[str]
    mae: List[Optional[float]]
    rmse: List[Optional[float]]
    r2: List[Optional[float]]
    mape: List[Optional[float]]


class ComparisonResponse(BaseModel):
    metrics: List[ModelMetricsRow]
    best_model_mae: Optional[str] = None
    best_model_r2: Optional[str] = None
    worst_model_mae: Optional[str] = None
    chart_data: ComparisonChartData


# ─── Analytics ───────────────────────────────────────────────────────────────

class PollutantTrendPoint(BaseModel):
    date: str
    value: float


class CorrelationCell(BaseModel):
    col1: str
    col2: str
    value: float


class SeasonStat(BaseModel):
    season: str
    avg_aqi: float
    max_aqi: float
    min_aqi: float
    count: int


class YoYPoint(BaseModel):
    year: int
    month: int
    month_name: str
    avg_aqi: float


class AnalyticsResponse(BaseModel):
    historical_trend: List[TrendDataPoint]
    pollutant_trends: Dict[str, List[PollutantTrendPoint]]
    correlation_matrix: List[CorrelationCell]
    seasonal_stats: List[SeasonStat]
    yoy_data: List[YoYPoint]
    monthly_pollutant_avg: Dict[str, List[float]]


# ─── Dataset Explorer ────────────────────────────────────────────────────────

class ColumnStats(BaseModel):
    mean: float
    median: float
    std: float
    min: float
    max: float
    q25: float
    q75: float


class DatasetRow(BaseModel):
    date: str
    aqi: float
    pm25: float
    pm10: float
    no2: float
    so2: float
    co: float
    o3: float


class DatasetResponse(BaseModel):
    total_rows: int
    page: int
    page_size: int
    total_pages: int
    statistics: Dict[str, ColumnStats]
    rows: List[DatasetRow]


# ─── Models Info ─────────────────────────────────────────────────────────────

class ModelInfo(BaseModel):
    key: str
    display_name: str
    description: str
    available: bool
    model_type: str
    feature_importance: Optional[Dict[str, float]] = None

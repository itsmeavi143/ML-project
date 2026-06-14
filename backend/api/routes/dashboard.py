"""
Dashboard API — GET /api/dashboard
Returns KPIs, trend data, monthly averages, annual summaries.
"""
import logging
from calendar import month_abbr
from fastapi import APIRouter
from api.schemas import (
    DashboardResponse, DashboardKPIs, TrendDataPoint,
    MonthlyDataPoint, AnnualDataPoint
)
from services.data_loader import DataLoader
from services.forecast_service import get_aqi_category

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Dashboard"])

MONTH_NAMES = [month_abbr[i] for i in range(1, 13)]


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard():
    df = DataLoader.get_df().copy()

    # ── KPIs ──────────────────────────────────────────────────────────────────
    latest_row = df.iloc[-1]
    latest_aqi = float(latest_row["AQI"])
    latest_cat = get_aqi_category(latest_aqi)

    max_row = df.loc[df["AQI"].idxmax()]
    min_row = df.loc[df["AQI"].idxmin()]

    # Year-over-year change
    current_year = df["Date"].dt.year.max()
    prev_year = current_year - 1
    avg_current = df[df["Date"].dt.year == current_year]["AQI"].mean()
    avg_prev = df[df["Date"].dt.year == prev_year]["AQI"].mean()
    yoy = round(((avg_current - avg_prev) / avg_prev) * 100, 2) if avg_prev else None

    kpis = DashboardKPIs(
        latest_aqi=round(latest_aqi, 1),
        latest_date=latest_row["Date"].strftime("%Y-%m-%d"),
        latest_category=latest_cat["category"],
        latest_color=latest_cat["color"],
        avg_aqi=round(float(df["AQI"].mean()), 1),
        max_aqi=round(float(max_row["AQI"]), 1),
        max_aqi_date=max_row["Date"].strftime("%Y-%m-%d"),
        min_aqi=round(float(min_row["AQI"]), 1),
        min_aqi_date=min_row["Date"].strftime("%Y-%m-%d"),
        total_records=len(df),
        date_range=f"{df['Date'].min().strftime('%b %d, %Y')} – {df['Date'].max().strftime('%b %d, %Y')}",
        yoy_change=yoy,
    )

    # ── Full trend (daily data — preserves true peaks and minimums) ──────────
    trend_data = [
        TrendDataPoint(
            date=row["Date"].strftime("%Y-%m-%d"),
            aqi=round(float(row["AQI"]), 1),
            **get_aqi_category(row["AQI"]),
        )
        for _, row in df.iterrows()
    ]

    # ── Monthly averages (across all years) ───────────────────────────────────
    df["month_num"] = df["Date"].dt.month
    monthly = df.groupby("month_num")["AQI"].agg(["mean", "max", "min"]).reset_index()
    monthly_data = [
        MonthlyDataPoint(
            month=MONTH_NAMES[int(row["month_num"]) - 1],
            month_num=int(row["month_num"]),
            avg_aqi=round(float(row["mean"]), 1),
            max_aqi=round(float(row["max"]), 1),
            min_aqi=round(float(row["min"]), 1),
        )
        for _, row in monthly.iterrows()
    ]

    # ── Annual summaries ──────────────────────────────────────────────────────
    df["year"] = df["Date"].dt.year
    annual = df.groupby("year")["AQI"].agg(["mean", "max", "min"]).reset_index()
    annual_data = [
        AnnualDataPoint(
            year=int(row["year"]),
            avg_aqi=round(float(row["mean"]), 1),
            max_aqi=round(float(row["max"]), 1),
            min_aqi=round(float(row["min"]), 1),
        )
        for _, row in annual.iterrows()
    ]

    return DashboardResponse(
        kpis=kpis,
        trend_data=trend_data,
        monthly_data=monthly_data,
        annual_data=annual_data,
    )

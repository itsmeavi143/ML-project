"""
Dataset Explorer API — GET /api/dataset
Returns paginated dataset rows + descriptive statistics per column.
Supports: page, page_size, sort_by, sort_order, search (date prefix),
          year, aqi_min/aqi_max filtering.
"""
import logging
from typing import Optional
from fastapi import APIRouter, Query

from api.schemas import DatasetResponse, DatasetRow, ColumnStats
from services.data_loader import DataLoader

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Dataset"])


@router.get("/dataset", response_model=DatasetResponse)
def get_dataset(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    sort_by: str = Query("date", pattern="^(date|aqi|pm25|pm10|no2|so2|co|o3)$"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    search: Optional[str] = Query(None, description="Filter by date prefix, e.g. '2021-06'"),
    year: Optional[int] = Query(None, description="Filter by specific year, e.g. 2023"),
    aqi_min: Optional[float] = Query(None, alias="aqi_min"),
    aqi_max: Optional[float] = Query(None, alias="aqi_max"),
    # Legacy param names kept for backwards compatibility
    filter_aqi_min: Optional[float] = Query(None),
    filter_aqi_max: Optional[float] = Query(None),
):
    df = DataLoader.get_df().copy()

    # ── Filtering ─────────────────────────────────────────────────────────────
    # Year filter (exact match on year part of date)
    if year is not None:
        df = df[df["Date"].dt.year == year]
    elif search:
        # Free-text date prefix search (e.g. "2021-06", "2021")
        df = df[df["Date"].dt.strftime("%Y-%m-%d").str.startswith(search)]

    # AQI range — support both param name styles
    effective_min = aqi_min if aqi_min is not None else filter_aqi_min
    effective_max = aqi_max if aqi_max is not None else filter_aqi_max
    if effective_min is not None:
        df = df[df["AQI"] >= effective_min]
    if effective_max is not None:
        df = df[df["AQI"] <= effective_max]

    # ── Sorting ───────────────────────────────────────────────────────────────
    col_map = {"date": "Date", "aqi": "AQI", "pm25": "PM2.5",
               "pm10": "PM10", "no2": "NO2", "so2": "SO2", "co": "CO", "o3": "O3"}
    sort_col = col_map.get(sort_by, "Date")
    df = df.sort_values(sort_col, ascending=(sort_order == "asc")).reset_index(drop=True)

    total_rows = len(df)
    total_pages = max(1, (total_rows + page_size - 1) // page_size)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end]

    # ── Rows ──────────────────────────────────────────────────────────────────
    rows = [
        DatasetRow(
            date=row["Date"].strftime("%Y-%m-%d"),
            aqi=round(float(row["AQI"]), 1),
            pm25=round(float(row["PM2.5"]), 2),
            pm10=round(float(row["PM10"]), 2),
            no2=round(float(row["NO2"]), 2),
            so2=round(float(row["SO2"]), 2),
            co=round(float(row["CO"]), 3),
            o3=round(float(row["O3"]), 2),
        )
        for _, row in page_df.iterrows()
    ]

    # ── Statistics ────────────────────────────────────────────────────────────
    raw_stats = DataLoader.get_instance().get_statistics()
    statistics = {
        k: ColumnStats(**v) for k, v in raw_stats.items()
    }

    return DatasetResponse(
        total_rows=total_rows,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        statistics=statistics,
        rows=rows,
    )

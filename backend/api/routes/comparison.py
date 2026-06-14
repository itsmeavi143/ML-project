"""
Model Comparison API — GET /api/comparison
Returns evaluation metrics for all trained models + chart data.
Triggers evaluation if DB is empty.
"""
import logging
from typing import Optional
from fastapi import APIRouter

from api.schemas import ComparisonResponse, ModelMetricsRow, ComparisonChartData
from services.evaluate_models import get_cached_metrics, evaluate_all_models
from database import SessionLocal, ModelMetric

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Comparison"])


@router.get("/comparison", response_model=ComparisonResponse)
def get_comparison(refresh: bool = False):
    # Use cached metrics unless refresh=true or DB is empty
    db = SessionLocal()
    count = db.query(ModelMetric).count()
    db.close()

    if count == 0 or refresh:
        logger.info("Running model evaluation...")
        metrics = evaluate_all_models()
    else:
        metrics = get_cached_metrics()

    if not metrics:
        return ComparisonResponse(
            metrics=[],
            chart_data=ComparisonChartData(labels=[], mae=[], rmse=[], r2=[], mape=[]),
        )

    # ── Build response rows ───────────────────────────────────────────────────
    rows = [
        ModelMetricsRow(
            model=m["model"],
            display_name=m["display_name"],
            mae=m.get("mae"),
            rmse=m.get("rmse"),
            r2=m.get("r2"),
            mape=m.get("mape"),
            training_time=m.get("training_time"),
            feature_importance=m.get("feature_importance"),
        )
        for m in metrics
    ]

    # ── Find best/worst ───────────────────────────────────────────────────────
    valid_mae = [(r.display_name, r.mae) for r in rows if r.mae is not None]
    valid_r2 = [(r.display_name, r.r2) for r in rows if r.r2 is not None]

    best_mae = min(valid_mae, key=lambda x: x[1])[0] if valid_mae else None
    worst_mae = max(valid_mae, key=lambda x: x[1])[0] if valid_mae else None
    best_r2 = max(valid_r2, key=lambda x: x[1])[0] if valid_r2 else None

    # ── Chart data ────────────────────────────────────────────────────────────
    chart_data = ComparisonChartData(
        labels=[r.display_name for r in rows],
        mae=[r.mae for r in rows],
        rmse=[r.rmse for r in rows],
        r2=[r.r2 for r in rows],
        mape=[r.mape for r in rows],
    )

    return ComparisonResponse(
        metrics=rows,
        best_model_mae=best_mae,
        best_model_r2=best_r2,
        worst_model_mae=worst_mae,
        chart_data=chart_data,
    )

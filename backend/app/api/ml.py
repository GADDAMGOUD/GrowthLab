from typing import Any
"""Machine learning model endpoints."""
from fastapi import APIRouter, HTTPException

from ..services import artifacts

router = APIRouter(prefix="/ml", tags=["Machine Learning"])


@router.get("/models/comparison", summary="Model comparison metrics")
async def model_comparison() -> dict[str, Any]:
    """Comparison of all trained models."""
    try:
        comp = artifacts.load_model_comparison()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="Model comparison not found") from exc

    # comp is a list of model comparison dicts
    comparison_list = comp if isinstance(comp, list) else []

    return {
        "comparison": comparison_list,
        "best_model": "Logistic Regression",  # from validated metrics
        "selection_metric": "cv_pr_auc_mean",
        "note": "CV PR-AUC used for model selection; test metrics on holdout set",
        "guardrails": {
            "holdout": "Test metrics computed on holdout set previously examined during development",
            "cv_method": "StratifiedKFold (5 splits)",
            "causality": "Response propensity is non-causal",
        },
    }


@router.get("/models/{model_name}/metrics", summary="Single model metrics")
async def model_metrics(model_name: str) -> dict[str, Any]:
    """Metrics for a specific model."""
    comp = artifacts.load_model_comparison()
    models = comp if isinstance(comp, list) else []
    matching = [m for m in models if m.get("model") == model_name]
    if not matching:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    return matching[0]



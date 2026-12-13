from typing import Any
"""SHAP explainability endpoints."""
from fastapi import APIRouter, HTTPException

from ..services import artifacts

router = APIRouter(prefix="/shap", tags=["Explainability"])


@router.get("/summary", summary="Global SHAP feature importance")
async def shap_summary() -> dict[str, Any]:
    """Global SHAP feature importance for the base uncalibrated model."""
    try:
        shap_sum = artifacts.load_shap_summary()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="SHAP summary not found") from exc

    return {
        "model": shap_sum.get("model"),
        "explained_model": shap_sum.get("explained_model"),
        "output_scale": shap_sum.get("output_scale"),
        "test_samples": shap_sum.get("test_samples"),
        "feature_count": shap_sum.get("feature_count"),
        "feature_importance": shap_sum.get("feature_importance"),
        "guardrails": {
            "model": "Base uncalibrated pipeline (Logistic Regression)",
            "output_scale": "Log-odds (not probability)",
            "causality": "SHAP values explain the base model's log-odds output; not causal",
            "calibrated_note": "Calibrated model uses same base pipeline with IsotonicRegression on top",
        },
    }


@router.get("/images", summary="SHAP visualization assets")
async def shap_images() -> dict[str, Any]:
    """List available SHAP visualization files."""
    from pathlib import Path

    shap_dir = Path(__file__).resolve().parents[4] / "docs" / "shap_validated"
    images = {}
    if shap_dir.exists():
        for ext in (".png", ".svg"):
            for f in shap_dir.glob(f"*{ext}"):
                images[f.name] = f"/static/shap/{f.name}"
    return {"images": images, "directory": str(shap_dir)}



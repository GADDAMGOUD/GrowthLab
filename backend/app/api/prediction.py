from typing import Any
"""Campaign response prediction endpoint."""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field

from ..services import prediction, artifacts

router = APIRouter(prefix="/predict", tags=["Prediction"])


class PredictionInput(BaseModel):
    """Customer feature payload for response prediction."""
    income: float | None = Field(None, ge=0)
    kidhome: int = Field(0, ge=0, le=10)
    teenhome: int = Field(0, ge=0, le=10)
    recency: int = Field(0, ge=0)
    mnt_wines: int = Field(0, ge=0)
    mnt_fruits: int = Field(0, ge=0)
    mnt_meat: int = Field(0, ge=0)
    mnt_fish: int = Field(0, ge=0)
    mnt_sweet: int = Field(0, ge=0)
    mnt_gold: int = Field(0, ge=0)
    num_deals_purchases: int = Field(0, ge=0)
    num_web_purchases: int = Field(0, ge=0)
    num_catalog_purchases: int = Field(0, ge=0)
    num_store_purchases: int = Field(0, ge=0)
    num_web_visits_month: int = Field(0, ge=0)
    complain: int = Field(0, ge=0, le=1)
    accepted_cmp1: int = Field(0, ge=0, le=1)
    accepted_cmp2: int = Field(0, ge=0, le=1)
    accepted_cmp3: int = Field(0, ge=0, le=1)
    accepted_cmp4: int = Field(0, ge=0, le=1)
    accepted_cmp5: int = Field(0, ge=0, le=1)
    education: str = "Graduation"
    marital_status: str = "Married"
    year_birth: int = Field(1970, ge=1920, le=2005)
    dt_customer: str = "2012-01-01"


@router.post("/response", summary="Predict campaign response probability")
async def predict_response(payload: PredictionInput = Body(...)) -> dict[str, Any]:
    """Predict calibrated campaign response probability for one customer."""
    try:
        result = prediction.predict_response(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc

    # Add feature availability note
    result["available_features"] = artifacts.load_feature_metadata().get("features", [])
    result["disclaimer"] = (
        "Probability is calibrated response propensity from validated model. "
        "NOT causal uplift. Do not interpret as individual treatment effect."
    )
    return result


@router.post("/batch-response", summary="Batch response prediction")
async def batch_predict_response(payloads: list[PredictionInput] = Body(...)) -> dict[str, Any]:
    """Batch response prediction with expected conversions."""
    try:
        expected = prediction.expected_conversions([p.model_dump() for p in payloads])
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {exc}") from exc

    return {
        "n_customers": len(payloads),
        "expected_conversions": round(expected, 2),
        "disclaimer": "Expected conversions based on calibrated propensity. Non-causal.",
    }



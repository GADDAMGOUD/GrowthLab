from typing import Any
"""Dataset overview and metadata endpoints."""
from fastapi import APIRouter, HTTPException

from ..services import artifacts

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.get("/summary", summary="Dataset summary statistics")
async def dataset_summary() -> dict[str, Any]:
    """Overview of both processed datasets."""
    try:
        prep_report = artifacts.load_preprocessing_report()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="Preprocessing report not found") from exc

    return {
        "marketing_ab": {
            "rows": prep_report["marketing_AB"].get("rows"),
            "columns": prep_report["marketing_AB"].get("columns"),
            "unique_users": prep_report["marketing_AB"].get("unique_users"),
            "conversion_rate_percent": prep_report["marketing_AB"].get("conversion_rate"),
            "group_counts": {
                "ad": prep_report["marketing_AB"].get("ad_count"),
                "psa": prep_report["marketing_AB"].get("psa_count"),
            },
            "conversions": {
                "ad": prep_report["marketing_AB"].get("ad_conversions"),
                "psa": prep_report["marketing_AB"].get("psa_conversions"),
            },
        },
        "marketing_campaign": {
            "rows": prep_report["marketing_campaign"].get("rows"),
            "columns": prep_report["marketing_campaign"].get("columns"),
            "unique_customers": prep_report["marketing_campaign"].get("unique_customers"),
            "response_rate_percent": prep_report["marketing_campaign"].get("response_rate"),
            "response_counts": {
                "accepted": prep_report["marketing_campaign"].get("response_accepted"),
                "declined": prep_report["marketing_campaign"].get("response_declined"),
            },
            "income_missing": prep_report["marketing_campaign"].get("income_missing"),
            "filtered_birth_years": prep_report["marketing_campaign"].get("filtered_birth_years"),
        },
    }



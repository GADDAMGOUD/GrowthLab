from typing import Any
"""Customer segmentation endpoints."""
from fastapi import APIRouter, HTTPException

from ..services import artifacts

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/segments", summary="Customer segmentation results")
async def customer_segments() -> dict[str, Any]:
    """K-Means customer segments with profiles."""
    try:
        seg = artifacts.load_segmentation_results()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="Segmentation results not found") from exc

    return {
        "method": "K-Means clustering on RFM + demographics",
        "optimal_k": seg.get("best_k"),
        "silhouette_best": seg.get("silhouette_best"),
        "features_used": seg.get("features_used"),
        "elbow_inertias": seg.get("inertias"),
        "silhouette_scores": seg.get("silhouettes"),
        "segments": seg.get("segment_profiles"),
    }


@router.get("/segments/{cluster_id}", summary="Single segment detail")
async def segment_detail(cluster_id: int) -> dict[str, Any]:
    """Details of a single customer segment."""
    seg = artifacts.load_segmentation_results()
    segments = seg.get("segment_profiles", [])
    matching = [s for s in segments if s.get("cluster") == cluster_id]
    if not matching:
        raise HTTPException(status_code=404, detail=f"Segment {cluster_id} not found")
    return matching[0]



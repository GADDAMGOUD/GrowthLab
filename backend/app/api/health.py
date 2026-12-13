
"""Health check and artifact status endpoints."""

from typing import Any
from fastapi import APIRouter, HTTPException
from ..services import artifacts

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", summary="Health check")
async def health_check() -> dict[str, Any]:
    """Basic health check endpoint."""
    return {"status": "ok", "service": "growthlab-api"}


@router.get("/artifacts", summary="Artifact availability map")
async def artifact_status() -> dict[str, Any]:
    """Return presence map for all critical artifacts."""
    return artifacts.artifact_health()


@router.get("/artifacts/{name}", summary="Check single artifact")
async def single_artifact(name: str) -> dict[str, Any]:
    """Check a single artifact by key."""
    status = artifacts.artifact_health()
    if name not in status:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown artifact: {name}"
        )
    return {"artifact": name, "present": status[name]}

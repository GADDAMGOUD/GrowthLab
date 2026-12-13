from typing import Any
"""Growth Optimizer / budget simulation endpoints."""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field

from ..services import optimizer

router = APIRouter(prefix="/optimizer", tags=["Growth Optimizer"])


class ScenarioInput(BaseModel):
    budget: float = Field(..., ge=0.0, le=10_000_000.0)
    cost_per_contact: float = Field(..., gt=0.0)
    profit_per_response: float = Field(..., gt=0.0)
    available_customers: int | None = Field(None, ge=0)


@router.get("/scenarios", summary="Pre-computed budget scenarios")
async def get_scenarios() -> dict[str, Any]:
    """List pre-computed budget scenarios from optimizer summary."""
    try:
        return optimizer.list_scenarios()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="Optimizer summary not found") from exc


@router.post("/simulate", summary="Run custom budget simulation")
async def simulate(input_data: ScenarioInput = Body(...)) -> dict[str, Any]:
    """Run a custom budget scenario simulation."""
    try:
        result = optimizer.custom_scenario(input_data.model_dump())
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Simulation failed: {exc}") from exc


@router.get("/recommendation", summary="Recommended scenario")
async def recommendation() -> dict[str, Any]:
    """Return the recommended budget scenario."""
    scenarios = optimizer.list_scenarios()
    return {"recommended": scenarios.get("recommended"), "disclaimer": scenarios.get("disclaimer")}



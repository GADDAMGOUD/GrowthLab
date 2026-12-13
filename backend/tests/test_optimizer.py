from httpx import ASGITransport
"""Growth Optimizer API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_optimizer_scenarios() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/optimizer/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert "scenarios" in data
    assert "recommended" in data
    assert len(data["scenarios"]) == 5


@pytest.mark.asyncio
async def test_optimizer_simulate() -> None:
    payload = {
        "budget": 2000.0,
        "cost_per_contact": 10.0,
        "profit_per_response": 100.0,
        "available_customers": 448,
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/optimizer/simulate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "expected_responses" in data
    assert data["targeted_customers"] == 173
    assert "disclaimer" in data


@pytest.mark.asyncio
async def test_optimizer_recommendation() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/optimizer/recommendation")
    assert response.status_code == 200
    data = response.json()
    assert "recommended" in data
    assert data["recommended"]["budget"] == 2000.0


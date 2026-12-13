from httpx import ASGITransport
"""A/B testing API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_ab_test_results() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/ab-testing/results")
    assert response.status_code == 200
    data = response.json()
    assert "group_stats" in data
    assert "lift" in data
    assert "statistical_tests" in data
    assert data["group_stats"]["ad"]["n"] == 564577


@pytest.mark.asyncio
async def test_power_calculator() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get(
            "/ab-testing/power-calculator",
            params={"baseline_rate": 0.02, "mde_percent": 0.5},
        )
    assert response.status_code == 200
    data = response.json()
    assert "sample_size_per_group" in data
    assert data["sample_size_per_group"] > 0


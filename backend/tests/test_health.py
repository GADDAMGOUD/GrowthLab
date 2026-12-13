from httpx import ASGITransport
"""Health and artifact tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health_check() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_artifact_status() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health/artifacts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "final_model" in data
    assert data["final_model"] is True


@pytest.mark.asyncio
async def test_single_artifact() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health/artifacts/final_model")
    assert response.status_code == 200
    assert response.json()["artifact"] == "final_model"


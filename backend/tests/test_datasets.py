from httpx import ASGITransport
"""Dataset API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_dataset_summary() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/datasets/summary")
    assert response.status_code == 200
    data = response.json()
    assert "marketing_ab" in data
    assert "marketing_campaign" in data
    assert data["marketing_ab"]["rows"] == 588101
    assert data["marketing_campaign"]["rows"] == 2237


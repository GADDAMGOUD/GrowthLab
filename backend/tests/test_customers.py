from httpx import ASGITransport
"""Customer segmentation API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_customer_segments() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/customers/segments")
    assert response.status_code == 200
    data = response.json()
    assert data["method"] == "K-Means clustering on RFM + demographics"
    assert data["optimal_k"] == 2


@pytest.mark.asyncio
async def test_segment_detail() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/customers/segments/0")
    assert response.status_code == 200
    data = response.json()
    assert data["cluster"] == 0
    assert "count" in data


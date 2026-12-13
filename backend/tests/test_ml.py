from httpx import ASGITransport
"""Machine learning API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_model_comparison() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/ml/models/comparison")
    assert response.status_code == 200
    data = response.json()
    assert "comparison" in data
    assert data["best_model"] == "Logistic Regression"  # Best by CV PR-AUC (0.6622)


@pytest.mark.asyncio
async def test_model_metrics() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/ml/models/XGBoost/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["model"] == "XGBoost"
    assert "cv_pr_auc_mean" in data  # Only CV metrics available in validated comparison


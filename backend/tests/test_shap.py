from httpx import ASGITransport
"""SHAP explainability API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_shap_summary() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/shap/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["model"] == "Logistic Regression"
    assert "feature_importance" in data
    assert "guardrails" in data
    assert data["guardrails"]["causality"] == "SHAP values explain the base model's log-odds output; not causal"


@pytest.mark.asyncio
async def test_shap_images() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/shap/images")
    assert response.status_code == 200
    data = response.json()
    assert "images" in data


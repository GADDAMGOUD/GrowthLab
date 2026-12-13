from httpx import ASGITransport
"""Prediction API tests."""
import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_predict_response() -> None:
    payload = {
        "income": 52000,
        "kidhome": 0,
        "teenhome": 0,
        "recency": 49,
        "mnt_wines": 300,
        "mnt_fruits": 50,
        "mnt_meat": 200,
        "mnt_fish": 30,
        "mnt_sweet": 40,
        "mnt_gold": 20,
        "num_deals_purchases": 2,
        "num_web_purchases": 5,
        "num_catalog_purchases": 1,
        "num_store_purchases": 3,
        "num_web_visits_month": 5,
        "complain": 0,
        "accepted_cmp1": 0,
        "accepted_cmp2": 0,
        "accepted_cmp3": 0,
        "accepted_cmp4": 0,
        "accepted_cmp5": 0,
        "education": "Graduation",
        "marital_status": "Married",
        "year_birth": 1975,
        "dt_customer": "2012-05-01",
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/predict/response", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "response_probability" in data
    assert "threshold" in data
    assert "predicted_response" in data
    assert 0.0 <= data["response_probability"] <= 1.0


@pytest.mark.asyncio
async def test_batch_predict() -> None:
    payload = [
        {
            "income": 52000,
            "kidhome": 0,
            "teenhome": 0,
            "recency": 49,
            "mnt_wines": 300,
            "mnt_fruits": 50,
            "mnt_meat": 200,
            "mnt_fish": 30,
            "mnt_sweet": 40,
            "mnt_gold": 20,
            "num_deals_purchases": 2,
            "num_web_purchases": 5,
            "num_catalog_purchases": 1,
            "num_store_purchases": 3,
            "num_web_visits_month": 5,
            "complain": 0,
            "accepted_cmp1": 0,
            "accepted_cmp2": 0,
            "accepted_cmp3": 0,
            "accepted_cmp4": 0,
            "accepted_cmp5": 0,
            "education": "Graduation",
            "marital_status": "Married",
            "year_birth": 1975,
            "dt_customer": "2012-05-01",
        }
    ]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/predict/batch-response", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "expected_conversions" in data
    assert data["n_customers"] == 1


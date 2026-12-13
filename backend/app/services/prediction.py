"""Prediction service — calibrated campaign response propensity.

The calibrated model outputs a probability; threshold from validation metadata
classifies predicted responders. This is *propensity*, not causal uplift.
"""
import logging
from typing import Any

import numpy as np
import pandas as pd

from .. import config
from . import artifacts

logger = logging.getLogger("growthlab.prediction")


def build_feature_frame(payload: dict[str, Any]) -> pd.DataFrame:
    """Build a single-row feature frame matching the validated feature metadata."""
    metadata = artifacts.load_feature_metadata()
    required = metadata["features"]

    row: dict[str, Any] = {}
    missing_required: list[str] = []

    # Engineered features computed from base payload fields
    engineered = {}

    # RFM monetary
    spend_cols = ["mnt_wines", "mnt_fruits", "mnt_meat", "mnt_fish", "mnt_sweet", "mnt_gold"]
    if all(c in payload for c in spend_cols):
        engineered["rfm_monetary"] = float(sum(payload[c] for c in spend_cols))

    # RFM frequency
    freq_cols = ["num_deals_purchases", "num_web_purchases", "num_catalog_purchases", "num_store_purchases"]
    if all(c in payload for c in freq_cols):
        engineered["rfm_frequency"] = float(sum(payload[c] for c in freq_cols))

    # RFM recency (alias for recency)
    if "recency" in payload:
        engineered["rfm_recency"] = float(payload["recency"])

    # Total children
    if "kidhome" in payload and "teenhome" in payload:
        engineered["total_children"] = float(payload["kidhome"] + payload["teenhome"])

    # Total accepted campaigns
    cmp_cols = ["accepted_cmp1", "accepted_cmp2", "accepted_cmp3", "accepted_cmp4", "accepted_cmp5"]
    if all(c in payload for c in ["accepted_cmp1", "accepted_cmp2", "accepted_cmp3", "accepted_cmp4", "accepted_cmp5"]):
        engineered["total_accepted_campaigns"] = float(sum(payload[c] for c in ["accepted_cmp1", "accepted_cmp2", "accepted_cmp3", "accepted_cmp4", "accepted_cmp5"]))

    # Tenure days
    if "dt_customer" in payload:
        dt_customer = pd.to_datetime(payload["dt_customer"], errors="coerce")
        ref_date = pd.Timestamp("2014-12-31")
        engineered["tenure_days"] = float((ref_date - pd.to_datetime(payload["dt_customer"], errors="coerce")).days)

    # Age
    if "year_birth" in payload:
        engineered["age"] = float(2014 - int(payload["year_birth"]))

    # rfm_recency is just recency
    if "recency" in payload:
        engineered["rfm_recency"] = float(payload["recency"])

    # total_children
    if "kidhome" in payload and "teenhome" in payload:
        engineered["total_children"] = float(payload["kidhome"] + payload["teenhome"])

    # total_accepted_campaigns
    cmp_cols = ["accepted_cmp1", "accepted_cmp2", "accepted_cmp3", "accepted_cmp4", "accepted_cmp5"]
    if all(c in payload for c in cmp_cols):
        engineered["total_accepted_campaigns"] = float(sum(payload[c] for c in cmp_cols))

    # Build row with all required features
    row: dict[str, Any] = {}
    missing_required: list[str] = []

    for feature in required:
        if feature in engineered:
            row[feature] = engineered[feature]
        elif feature in payload:
            row[feature] = payload[feature]
        else:
            missing_required.append(feature)

    if missing_required:
        raise ValueError(f"Missing required features: {', '.join(sorted(missing_required))}")

    return pd.DataFrame([row])


def predict_response(payload: dict[str, Any]) -> dict[str, Any]:
    """Predict calibrated response probability for one customer profile."""
    model = artifacts.load_final_model()
    metadata = artifacts.load_feature_metadata()
    final_metrics = artifacts.load_final_metrics()

    frame = build_feature_frame(payload)
    try:
        probability = float(model.predict_proba(frame)[0, 1])
    except Exception as exc:  # noqa: BLE001
        logger.exception("Prediction failed")
        raise RuntimeError(f"Model inference failed: {exc}") from exc

    threshold = float(metadata.get("threshold", final_metrics["threshold"]))
    prediction = int(probability >= threshold)

    return {
        "response_probability": probability,
        "threshold": threshold,
        "predicted_response": prediction,
        "model": final_metrics["best_model"],
        "calibrated": True,
        "interpretation": (
            "Calibrated propensity score from the validated model. "
            "Propensity is NOT causal uplift and must not be interpreted as "
            "individual treatment effect."
        ),
    }


def expected_conversions(payloads: list[dict[str, Any]]) -> float:
    """Sum of predicted probabilities for a batch of customers."""
    model = artifacts.load_final_model()
    frames = pd.concat([build_feature_frame(p) for p in payloads], ignore_index=True)
    probs = model.predict_proba(frames)[:, 1]
    return float(np.sum(probs))

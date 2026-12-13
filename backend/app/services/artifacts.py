"""Artifact loading service — reads validated model, stats and segmentation artifacts."""
import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from .. import config

logger = logging.getLogger("growthlab.artifacts")


class ArtifactNotFoundError(FileNotFoundError):
    """Raised when a required artifact file is missing."""


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ArtifactNotFoundError(f"Artifact not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_final_metrics() -> dict[str, Any]:
    """Validated model metrics (calibrated Logistic Regression)."""
    return _read_json(config.FINAL_METRICS_PATH)


@lru_cache(maxsize=1)
def load_model_comparison() -> dict[str, Any]:
    """Model comparison results."""
    return _read_json(config.MODEL_COMPARISON_PATH)


@lru_cache(maxsize=1)
def load_feature_metadata() -> dict[str, Any]:
    """Feature metadata: features, numerical, categorical, threshold."""
    return _read_json(config.FEATURE_METADATA_PATH)


@lru_cache(maxsize=1)
def load_statistical_summary() -> dict[str, Any]:
    """A/B test statistical intelligence results (SRM unverified)."""
    return _read_json(config.STATISTICAL_SUMMARY_PATH)


@lru_cache(maxsize=1)
def load_eda_summary() -> dict[str, Any]:
    """Exploratory data analysis summary."""
    return _read_json(config.EDA_SUMMARY_PATH)


@lru_cache(maxsize=1)
def load_preprocessing_report() -> dict[str, Any]:
    """Dataset preprocessing report."""
    return _read_json(config.PREPROCESSING_REPORT_PATH)


@lru_cache(maxsize=1)
def load_segmentation_results() -> dict[str, Any]:
    """K-Means customer segmentation results."""
    return _read_json(config.SEGMENTATION_RESULTS_PATH)


@lru_cache(maxsize=1)
def load_optimizer_summary() -> dict[str, Any]:
    """Growth Optimizer simulation results (hypothetical)."""
    return _read_json(config.OPTIMIZER_SUMMARY_PATH)


@lru_cache(maxsize=1)
def load_shap_summary() -> dict[str, Any]:
    """SHAP explainability summary (base uncalibrated model, log-odds)."""
    shap_path = config.SHAP_DIR / "shap_summary.json"
    return _read_json(shap_path)


@lru_cache(maxsize=1)
def load_final_model() -> Any:
    """Validated calibrated prediction pipeline."""
    if not config.FINAL_MODEL_PATH.exists():
        raise ArtifactNotFoundError(f"Model not found: {config.FINAL_MODEL_PATH}")
    return joblib.load(config.FINAL_MODEL_PATH)


@lru_cache(maxsize=1)
def load_base_pipeline() -> Any:
    """Uncalibrated base pipeline used for SHAP explanations."""
    if not config.BASE_PIPELINE_PATH.exists():
        raise ArtifactNotFoundError(f"Pipeline not found: {config.BASE_PIPELINE_PATH}")
    return joblib.load(config.BASE_PIPELINE_PATH)


@lru_cache(maxsize=1)
def load_customer_rankings() -> Any:
    """Customer response probability rankings used by the optimizer."""
    rankings_path = config.OPTIMIZER_DIR / "customer_rankings.parquet"
    if not rankings_path.exists():
        raise ArtifactNotFoundError(f"Rankings not found: {rankings_path}")
    import pandas as pd

    return pd.read_parquet(rankings_path)


def artifact_health() -> dict[str, bool]:
    """Boolean presence map for all critical artifacts."""
    return {
        "final_model": config.FINAL_MODEL_PATH.exists(),
        "base_pipeline": config.BASE_PIPELINE_PATH.exists(),
        "final_metrics": config.FINAL_METRICS_PATH.exists(),
        "model_comparison": config.MODEL_COMPARISON_PATH.exists(),
        "feature_metadata": config.FEATURE_METADATA_PATH.exists(),
        "statistical_summary": config.STATISTICAL_SUMMARY_PATH.exists(),
        "eda_summary": config.EDA_SUMMARY_PATH.exists(),
        "segmentation_results": config.SEGMENTATION_RESULTS_PATH.exists(),
        "optimizer_summary": config.OPTIMIZER_SUMMARY_PATH.exists(),
        "shap_summary": (config.SHAP_DIR / "shap_summary.json").exists(),
        "customer_rankings": (config.OPTIMIZER_DIR / "customer_rankings.parquet").exists(),
    }

"""Application configuration loaded from environment variables."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.getenv("GROWTHLAB_DATA_DIR", BASE_DIR / "data"))
DOCS_DIR = Path(os.getenv("GROWTHLAB_DOCS_DIR", BASE_DIR / "docs"))

PROCESSED_DIR = DATA_DIR / "processed"
ML_VALIDATED_DIR = DATA_DIR / "ml" / "validated"
SEGMENTATION_DIR = DATA_DIR / "segmentation"
OPTIMIZER_DIR = DATA_DIR / "optimizer"
STAT_VIZ_DIR = DOCS_DIR / "stat_viz"
EDA_VIZ_DIR = DOCS_DIR / "eda_viz"
SHAP_DIR = DOCS_DIR / "shap_validated"

FINAL_MODEL_PATH = ML_VALIDATED_DIR / "final_model.joblib"
BASE_PIPELINE_PATH = ML_VALIDATED_DIR / "base_pipeline.joblib"
FINAL_METRICS_PATH = ML_VALIDATED_DIR / "final_metrics.json"
MODEL_COMPARISON_PATH = ML_VALIDATED_DIR / "model_comparison.json"
FEATURE_METADATA_PATH = ML_VALIDATED_DIR / "feature_metadata.json"
VALIDATION_SPLIT_PATH = ML_VALIDATED_DIR / "validation_split.joblib"

STATISTICAL_SUMMARY_PATH = BASE_DIR / "docs" / "stat_viz" / "statistical_summary.json"
EDA_SUMMARY_PATH = BASE_DIR / "docs" / "eda_viz" / "eda_summary.json"
PREPROCESSING_REPORT_PATH = BASE_DIR / "data" / "processed" / "preprocessing_report.json"
SEGMENTATION_RESULTS_PATH = BASE_DIR / "data" / "segmentation" / "segmentation_results.json"
OPTIMIZER_SUMMARY_PATH = BASE_DIR / "data" / "optimizer" / "optimizer_summary.json"

# API metadata
API_TITLE = "GrowthLab API"
API_DESCRIPTION = (
    "GrowthLab marketing intelligence API — A/B testing statistics, customer segmentation, "
    "campaign response prediction, explainability and budget simulation. "
    "All financial simulations are hypothetical; response propensity is non-causal."
)
API_VERSION = "1.0.0"

# CORS
CORS_ORIGINS = os.getenv(
    "GROWTHLAB_CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
).split(",")

# Inference guardrails
MAX_BUDGET = 10_000_000.0
MIN_BUDGET = 0.0

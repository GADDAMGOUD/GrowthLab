# GrowthLab — Project Status

## Tagline
**Turn Experiments into Growth** — A professional Data Science portfolio application for A/B testing, statistical analysis, and marketing campaign optimization.

---

## Phase 1-3: Completed ✅
Preprocessing, EDA, and Statistical Intelligence complete. See Phase 4-7 for current status.

---

## Phase 4/5: Customer Intelligence & ML ✅ COMPLETED

### Model Comparison (Best by CV PR-AUC: Logistic Regression)
| Model | CV PR-AUC | Test PR-AUC | Test ROC-AUC | Test F1 |
|-------|-----------|-------------|--------------|---------|
| Logistic Regression | **0.6622** | 0.6138 | 0.8877 | 0.540 |
| XGBoost | 0.6025 | 0.6319 | 0.8872 | 0.536 |
| Random Forest | 0.5759 | 0.6067 | 0.8849 | 0.550 |
| Decision Tree | 0.3228 | 0.2886 | 0.6035 | 0.423 |
| Dummy | 0.1535 | 0.1535 | 0.5134 | 0.175 |

### Calibrated Production Model
- **Model**: Logistic Regression + IsotonicRegression (threshold=0.2353)
- **Test PR-AUC**: 0.6098 | **ROC-AUC**: 0.8867 | **F1**: 0.5563
- **Calibration**: Brier 0.1297 → 0.0840 (improved)
- Artifacts: `data/ml/validated/final_model.joblib`, `final_metrics.json`, `base_pipeline.joblib`

### SHAP Explainability
- Base uncalibrated model (log-odds)
- Top features: tenure_days (0.898), recency (0.841), total_accepted_campaigns (0.808)
- Artifacts: `docs/shap_validated/shap_summary.json`, `shap_summary.png`

### Growth Optimizer (Hypothetical)
- Calibrated Logistic Regression, non-causal propensity
- Recommended: $2000 → 173 targeted, 56.75 expected responses, $3,945 net profit, 228% ROI
- Artifacts: `data/optimizer/optimizer_summary.json`

---

## Phase 7: FastAPI Backend ✅ COMPLETED

### API Endpoints (13)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health + artifact availability |
| `/health/artifacts` | GET | Artifact presence map |
| `/datasets/summary` | GET | Dataset dimensions & stats |
| `/ab-testing/results` | GET | Lift, Z-test, Chi-square, CI, SRM (unverified), Power |
| `/ab-testing/power-calculator` | GET | Sample size / MDE calculator |
| `/customers/segments` | GET | K-Means segments (K=2, Silhouette=0.314) |
| `/ml/models/comparison` | GET | All model metrics + CV |
| `/ml/models/{name}/metrics` | GET | Single model detail |
| `/predict/response` | POST | Calibrated propensity (threshold=0.235) |
| `/predict/batch-response` | POST | Batch expected conversions |
| `/shap/summary` | GET | Global SHAP (base model, log-odds) |
| `/optimizer/scenarios` | GET | Pre-computed budget scenarios |
| `/optimizer/simulate` | POST | Custom budget simulation |

### Guardrails Applied
- SRM: "unverified - intended allocation unknown"
- Causality: "non-causal propensity", "not individual treatment effect"
- Financial: "HYPOTHETICAL simulation", "do not guarantee outcomes"
- SHAP on base uncalibrated model (log-odds)
- Calibration: SHAP on base, prediction on calibrated

### Tests
- 8 test files in `backend/tests/`
- Run: `cd backend && .venv\Scripts\python.exe -m pytest tests/ -v`

---

## Project Roadmap

| Phase | Name | Status |
|-------|------|--------|
| Phase 0-3 | Setup, Preprocessing, EDA, Stats | ✅ Completed |
| Phase 4-5 | Customer Intelligence & ML | ✅ Completed |
| Phase 6 | Growth Optimizer | ✅ Completed |
| Phase 7 | FastAPI Backend & Testing | ✅ Completed |
| Phase 8 | React SaaS Frontend | ⏸️ Pending |
| Phase 9 | Docker & CI/CD | ⏸️ Pending |
| Phase 10 | Portfolio Deliverables | ⏸️ Pending |

---

## To Test Backend Manually

```bash
cd backend
.venv\Scripts\python.exe -m pytest tests/ -v
.venv\Scripts\uvicorn app.main:app --reload --port 8000
# Visit http://localhost:8000/docs
```

---

## Next Phase (Phase 8)
React SaaS Frontend (10 Pages) — Connect to live backend APIs.
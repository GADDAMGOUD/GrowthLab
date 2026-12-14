# GrowthLab

### Turn Experiments into Growth

An end-to-end marketing intelligence platform combining A/B testing,
statistical inference, customer segmentation, explainable machine learning,
and campaign budget optimization.

Developed by **Gaddam Harsha Goud**.

## Project Overview

GrowthLab addresses key marketing analytics questions:

- Does advertisement exposure correspond to higher conversion rates?
- How many participants are required for a future A/B experiment?
- Which customer segments exhibit higher historical response rates?
- Which customers are more likely to respond to a campaign?
- How can a hypothetical campaign budget be allocated efficiently?

## Key Results

| Metric | Result |
|---|---:|
| A/B testing users | 588,101 |
| Cleaned customer records | 2,237 |
| Advertisement conversion rate | 2.55% |
| Control conversion rate | 1.79% |
| Observed relative conversion lift | 43.09% |
| Absolute conversion difference | 0.769 percentage points |
| Customer segments | 2 |
| Models compared | 5 |
| Selected model | Logistic Regression |
| Holdout ROC-AUC | 88.67% |
| Holdout PR-AUC (Average Precision) | 60.98% |
| Holdout F1-score | 55.63% |
| Backend API routes | 17 |
| Backend tests passed | 17/17 |
| Frontend pages | 10 |

## Application Modules

1. **Home** - Platform overview and navigation.
2. **Executive Dashboard** - Business KPIs and analytical insights.
3. **Data Explorer** - Dataset profiles and 15 EDA visualizations.
4. **Experiment Lab** - A/B testing and interactive sample size calculator.
5. **Statistical Intelligence** - Hypothesis testing, confidence intervals and effect sizes.
6. **Customer Intelligence** - RFM-inspired customer segmentation.
7. **ML Studio** - Model comparison, calibration and SHAP explainability.
8. **Conversion Predictor** - Interactive customer response prediction.
9. **Growth Optimizer** - Hypothetical campaign budget simulation.
10. **Reports** - Analytical reports, CSV export and browser PDF printing.

## Datasets

### Marketing A/B Testing

Source:
https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing

Contains advertisement and PSA control groups, conversion outcomes,
advertisement counts and exposure timing information.

### Customer Personality Analysis

Source:
https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis

Contains customer demographics, spending behavior, purchase frequency,
historical campaign acceptance and response outcomes.

The two datasets are analyzed independently and are not joined.

Raw datasets are excluded from version control. Obtain them from their
original sources and review the applicable dataset licenses.

## Data Science Methodology

### Data Preparation

- Missing value analysis
- Duplicate and consistency checks
- Removal of unnecessary index columns
- Filtering anomalous birth years
- Feature engineering
- Numerical imputation and scaling
- Categorical encoding

### Statistical Analysis

- Two-proportion Z-test
- Chi-square test
- Confidence intervals
- Cohen's h effect size
- Statistical power analysis
- Prospective sample size calculation
- Sample ratio mismatch assessment

The original intended experiment allocation is unknown.
Therefore, sample ratio mismatch remains unverified.

### Customer Segmentation

K-Means clustering using recency, purchase frequency proxies,
monetary spending and demographic features.

| Segment | Customers | Observed response rate |
|---|---:|---:|
| Cluster 0 | 1,019 | 21.39% |
| Cluster 1 | 1,218 | 9.52% |

Silhouette score: 0.314, indicating modest cluster separation.

### Machine Learning

Five models were compared:

| Model | Mean CV Average Precision |
|---|---:|
| Logistic Regression | 0.6622 |
| XGBoost | 0.6312 |
| Random Forest | 0.5608 |
| Decision Tree | 0.4262 |
| Dummy Classifier | 0.1492 |

Logistic Regression was selected using five-fold stratified
cross-validation average precision.

Preprocessing was fitted within the cross-validation pipeline.

The selected model uses sigmoid probability calibration and
a decision threshold selected using training out-of-fold F1.

### Final Model Evaluation

| Metric | Result |
|---|---:|
| Accuracy | 85.04% |
| Precision | 50.00% |
| Recall | 62.69% |
| F1-score | 55.63% |
| ROC-AUC | 88.67% |
| Average Precision | 60.98% |
| Decision threshold | 23.53% |
| Brier score before calibration | 0.1297 |
| Brier score after calibration | 0.0840 |

The evaluation holdout was previously examined during development.
These results should not be interpreted as independent external validation.

### Explainable Machine Learning

SHAP is used to visualize global feature importance and individual
predictions from the uncalibrated Logistic Regression base model.

SHAP values describe model contributions in log-odds space,
not causal effects or calibrated probability contributions.

### Campaign Optimization

Customers are ranked by calibrated response probability.

The simulator selects customers with positive expected contribution
subject to the campaign budget.

Illustrative scenario:

| Parameter | Value |
|---|---:|
| Available budget | 2,000 units |
| Cost per contact | 10 units |
| Contribution per response | 100 units |
| Targeted customers | 173 |
| Campaign cost | 1,730 units |
| Unused budget | 270 units |
| Expected responses | 56.75 |
| Expected net profit | 3,945.22 units |
| Simulated ROI | 228.05% |

These are hypothetical outcomes based on assumed campaign economics,
not actual financial results or causal incremental returns.

## System Architecture

```mermaid
flowchart TD
    A[Public Marketing Datasets] --> B[Data Preprocessing]
    B --> C[Exploratory Data Analysis]
    C --> D[Statistical Analysis]
    C --> E[Customer Segmentation]
    C --> F[Machine Learning]
    F --> G[Calibration and SHAP]
    G --> H[Response Prediction]
    H --> I[Campaign Simulation]
    D --> J[FastAPI Backend]
    E --> J
    G --> J
    I --> J
    J --> K[React Analytics Application]
    K --> L[Business Reports]
```

## Technology Stack

**Data Science:** Python, Pandas, NumPy, SciPy, Statsmodels,
Scikit-learn, XGBoost, SHAP.

**Backend:** FastAPI, Uvicorn, Pydantic.

**Frontend:** React, TypeScript, Tailwind CSS, Framer Motion,
Recharts, Vite, Lucide React.

**Testing:** Pytest, HTTPX.

## Project Structure

```text
GrowthLab/
    backend/
        app/
        tests/
    data/
        raw/
        processed/
        ml/
        segmentation/
        optimizer/
    docs/
        eda_viz/
        stat_viz/
        shap_validated/
    frontend/
        public/
        src/
    scripts/
    requirements.txt
    README.md
    .gitignore
```

Some data and generated artifacts may be excluded from the repository.
Required datasets and artifacts must be available locally before running
the complete application.

## Local Installation

Python 3.12 and Node.js are recommended.

From the project root, create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Place the source datasets in:

```text
data/raw/marketing_AB.csv
data/raw/marketing_campaign.csv
```

Ensure the required processed datasets, validated model and analytical
artifacts have been generated before starting the application.

### Start Backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

### Start Frontend

Open a separate terminal:

```powershell
npm.cmd --prefix frontend install
npm.cmd --prefix frontend run dev
```

Application:

http://localhost:5173

### Run Tests

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -q
```

Latest verified local result: 17 passed.

### Production Frontend Build

```powershell
npm.cmd --prefix frontend run build
```

The frontend build succeeds. Bundle size optimization remains
a future improvement.

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /health |
| GET | /health/artifacts |
| GET | /health/artifacts/{name} |
| GET | /datasets/summary |
| GET | /ab-testing/results |
| GET | /ab-testing/power-calculator |
| GET | /customers/segments |
| GET | /customers/segments/{cluster_id} |
| GET | /ml/models/comparison |
| GET | /ml/models/{model_name}/metrics |
| POST | /predict/response |
| POST | /predict/batch-response |
| GET | /shap/summary |
| GET | /shap/images |
| GET | /optimizer/scenarios |
| POST | /optimizer/simulate |
| GET | /optimizer/recommendation |

## Responsible Data Science

- Observed conversion differences require verified randomization
  before causal interpretation.
- Advertisement counts are post-treatment variables.
- Customer response propensity is not causal uplift.
- Customer clusters are descriptive, not causal.
- Historical model performance may not generalize to current populations.
- Feature availability and demographic fairness require further review.
- Campaign costs and contribution assumptions are hypothetical.
- Independent external validation is recommended before business deployment.

## Future Enhancements

- Independent temporal model validation
- Causal uplift modeling
- Experiment monitoring and automated SRM detection
- Model drift monitoring
- Authentication and authorization
- Frontend code splitting
- Dependency security review
- Docker and CI/CD
- Public cloud deployment

## Author

**Gaddam Harsha Goud**

Data Science | Machine Learning | Data Analytics

GitHub: https://github.com/GADDAMGOUD

Portfolio: https://gaddamgoud.github.io/Harsha-AI-Portfolio/

---

GrowthLab - Turn Experiments into Growth.

## Live Application

- **Live Demo:** https://growthlab-iota.vercel.app
- **GitHub Repository:** https://github.com/GADDAMGOUD/GrowthLab
- **Backend API:** https://growthlab-api-vo7n.onrender.com
- **Swagger Documentation:** https://growthlab-api-vo7n.onrender.com/docs

### Deployment Architecture

- Frontend: React, TypeScript, Tailwind CSS and Vercel.
- Backend: Python, FastAPI and Render.
- Machine Learning: Scikit-learn and calibrated Logistic Regression.
- Explainability: Aggregate SHAP visualizations.

### Quality Assurance

- 17 automated backend tests passed locally.
- All 10 live application pages verified.
- Five interactive functionality checks passed.
- Individual customer SHAP images excluded from public deployment.

### Important Notes

- The free backend hosting may experience an initial cold start.
- Public budget simulations use synthetic demo probabilities.
- Simulated ROI does not represent actual business profit.
- Response predictions represent propensity, not causal uplift.
- Individual customer explanations are retained locally for privacy.


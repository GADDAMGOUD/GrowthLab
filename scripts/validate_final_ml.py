
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate,
    cross_val_predict
)
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    brier_score_loss,
    precision_recall_curve
)
from xgboost import XGBClassifier

SEED = 42
OUT = "data/ml/validated"
os.makedirs(OUT, exist_ok=True)

print("=== GrowthLab: Final ML Validation ===")

# 1. Load cleaned data
df = pd.read_parquet(
    "data/processed/customer_cleaned.parquet"
)

# 2. Feature engineering
spend_cols = [
    "mnt_wines", "mnt_fruits", "mnt_meat",
    "mnt_fish", "mnt_sweet", "mnt_gold"
]

freq_cols = [
    "num_deals_purchases", "num_web_purchases",
    "num_catalog_purchases", "num_store_purchases"
]

cmp_cols = [
    "accepted_cmp1", "accepted_cmp2",
    "accepted_cmp3", "accepted_cmp4",
    "accepted_cmp5"
]

df["rfm_monetary"] = df[spend_cols].sum(axis=1)
df["rfm_frequency"] = df[freq_cols].sum(axis=1)
df["total_children"] = df["kidhome"] + df["teenhome"]

df["total_accepted_campaigns"] = (
    df[cmp_cols].sum(axis=1)
)

df["dt_customer"] = pd.to_datetime(
    df["dt_customer"], errors="coerce"
)

df["tenure_days"] = (
    pd.Timestamp("2014-12-31") - df["dt_customer"]
).dt.days

df["age"] = 2014 - df["year_birth"]

# 3. Define features
categorical = ["education", "marital_status"]

exclude = [
    "response", "customer_id",
    "dt_customer", "year_birth",
    "rfm_recency"
] + categorical + cmp_cols

numerical = [
    c for c in df.select_dtypes(include="number").columns
    if c not in exclude
]

features = categorical + numerical

X = df[features].copy()
y = df["response"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=SEED,
    stratify=y
)

print("Training:", X_train.shape)
print("Testing:", X_test.shape)

# 4. Leakage-safe preprocessing
def make_preprocessor():
    return ColumnTransformer([
        (
            "num",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler())
            ]),
            numerical
        ),
        (
            "cat",
            Pipeline([
                ("imputer", SimpleImputer(
                    strategy="most_frequent"
                )),
                ("encoder", OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                ))
            ]),
            categorical
        )
    ])

# 5. Define models
ratio = (
    (y_train == 0).sum() /
    (y_train == 1).sum()
)

models = {
    "Dummy": DummyClassifier(
        strategy="prior"
    ),

    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=SEED
    ),

    "Decision Tree": DecisionTreeClassifier(
        max_depth=5,
        class_weight="balanced",
        random_state=SEED
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=SEED,
        n_jobs=2
    ),

    "XGBoost": XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        scale_pos_weight=float(ratio),
        eval_metric="logloss",
        random_state=SEED,
        n_jobs=2
    )
}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=SEED
)

results = []
pipelines = {}

# 6. Cross-validation
for name, model in models.items():

    print(f"\nEvaluating {name}...", flush=True)

    pipeline = Pipeline([
        ("preprocessor", make_preprocessor()),
        ("classifier", model)
    ])

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring={
            "pr_auc": "average_precision",
            "roc_auc": "roc_auc"
        },
        n_jobs=1,
        error_score="raise"
    )

    result = {
        "model": name,
        "cv_pr_auc_mean": float(
            scores["test_pr_auc"].mean()
        ),
        "cv_pr_auc_std": float(
            scores["test_pr_auc"].std()
        ),
        "cv_roc_auc_mean": float(
            scores["test_roc_auc"].mean()
        )
    }

    results.append(result)
    pipelines[name] = pipeline

    print(
        f"CV PR-AUC: {result['cv_pr_auc_mean']:.4f}",
        flush=True
    )

# 7. Select best model using CV only
results.sort(
    key=lambda r: r["cv_pr_auc_mean"],
    reverse=True
)

best_name = results[0]["model"]
best_pipeline = pipelines[best_name]

print("\nSelected model:", best_name)

# 8. Probability calibration
calibrated = CalibratedClassifierCV(
    estimator=best_pipeline,
    method="sigmoid",
    cv=3
)

print("Generating calibrated OOF predictions...")

oof_prob = cross_val_predict(
    calibrated,
    X_train,
    y_train,
    cv=cv,
    method="predict_proba",
    n_jobs=1
)[:, 1]

# 9. Tune threshold using training data only
precision, recall, thresholds = precision_recall_curve(
    y_train, oof_prob
)

f1_scores = (
    2 * precision[:-1] * recall[:-1] /
    (precision[:-1] + recall[:-1] + 1e-10)
)

threshold = float(
    thresholds[np.argmax(f1_scores)]
)

print("Selected threshold:", round(threshold, 4))

# 10. Fit final models
print("Fitting final models...")

best_pipeline.fit(X_train, y_train)
calibrated.fit(X_train, y_train)

raw_prob = best_pipeline.predict_proba(X_test)[:, 1]
y_prob = calibrated.predict_proba(X_test)[:, 1]
y_pred = (y_prob >= threshold).astype(int)

# 11. Holdout evaluation
metrics = {
    "best_model": best_name,
    "threshold": threshold,
    "accuracy": float(accuracy_score(y_test, y_pred)),
    "precision": float(
        precision_score(y_test, y_pred, zero_division=0)
    ),
    "recall": float(
        recall_score(y_test, y_pred, zero_division=0)
    ),
    "f1": float(
        f1_score(y_test, y_pred, zero_division=0)
    ),
    "roc_auc": float(roc_auc_score(y_test, y_prob)),
    "pr_auc": float(
        average_precision_score(y_test, y_prob)
    ),
    "brier_score_before_calibration": float(
        brier_score_loss(y_test, raw_prob)
    ),
    "brier_score_after_calibration": float(
        brier_score_loss(y_test, y_prob)
    ),
    "confusion_matrix": confusion_matrix(
        y_test, y_pred
    ).tolist(),
    "evaluation_limitation": (
        "Holdout previously examined during development."
    ),
    "threshold_objective": "Maximum training OOF F1"
}

# 12. Save validated artifacts
joblib.dump(
    calibrated,
    f"{OUT}/final_model.joblib"
)

joblib.dump(
    best_pipeline,
    f"{OUT}/base_pipeline.joblib"
)

joblib.dump({
    "X_train": X_train,
    "X_test": X_test,
    "y_train": y_train,
    "y_test": y_test
}, f"{OUT}/validation_split.joblib")

with open(f"{OUT}/model_comparison.json", "w") as f:
    json.dump(results, f, indent=2)

with open(f"{OUT}/final_metrics.json", "w") as f:
    json.dump(metrics, f, indent=2)

with open(f"{OUT}/feature_metadata.json", "w") as f:
    json.dump({
        "features": features,
        "numerical": numerical,
        "categorical": categorical,
        "threshold": threshold
    }, f, indent=2)

print("\n=== FINAL RESULTS ===")
print(json.dumps(metrics, indent=2))

print("\nML validation completed successfully!")
print("Artifacts saved to:", OUT)

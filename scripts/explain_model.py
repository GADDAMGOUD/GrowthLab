
import os
import json
import joblib
import shap
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SHAP_DIR = "docs/shap_viz"
os.makedirs(SHAP_DIR, exist_ok=True)

print("=== SHAP Explainability: Logistic Regression ===")

# Load existing processed datasets
data = joblib.load("data/ml/train_test_split.joblib")

X_train = data["X_train"]
X_test = data["X_test"]
feature_names = list(data["feature_names"])

# Load selected model
model = joblib.load(
    "data/ml/models/logistic_regression.joblib"
)

assert X_test.shape[1] == model.n_features_in_
assert len(feature_names) == X_test.shape[1]

print("Training shape:", X_train.shape)
print("Testing shape:", X_test.shape)

# Calculate SHAP values
print("Computing SHAP values...")

background = shap.sample(X_train, 100, random_state=42)
explainer = shap.LinearExplainer(model, background)
explanation = explainer(X_test)
explanation.feature_names = feature_names

shap_values = explanation.values

# Beeswarm plot
shap.plots.beeswarm(
    explanation, max_display=20, show=False
)
plt.savefig(
    f"{SHAP_DIR}/shap_summary.png",
    dpi=150, bbox_inches="tight"
)
plt.close()
print("Summary plot saved")

# Global importance plot
shap.plots.bar(
    explanation, max_display=20, show=False
)
plt.savefig(
    f"{SHAP_DIR}/shap_bar.png",
    dpi=150, bbox_inches="tight"
)
plt.close()
print("Importance plot saved")

# Feature importance
importance = np.abs(shap_values).mean(axis=0)
top_indices = np.argsort(importance)[::-1]

# Individual customer explanations
for i in range(min(5, len(X_test))):
    shap.plots.waterfall(
        explanation[i], max_display=15, show=False
    )
    plt.savefig(
        f"{SHAP_DIR}/shap_waterfall_{i}.png",
        dpi=150, bbox_inches="tight"
    )
    plt.close()

print("Individual explanations saved")

# Save dashboard-ready results
summary = {
    "model": "Logistic Regression",
    "output_scale": "log_odds",
    "test_samples": int(X_test.shape[0]),
    "feature_count": int(X_test.shape[1]),
    "feature_importance": [
        {
            "feature": feature_names[i],
            "importance": float(importance[i])
        }
        for i in top_indices
    ]
}

with open(
    f"{SHAP_DIR}/shap_summary.json", "w"
) as f:
    json.dump(summary, f, indent=2)

joblib.dump({
    "shap_values": shap_values,
    "base_values": explanation.base_values,
    "X_test": X_test,
    "feature_names": feature_names
}, "data/ml/shap_explanations.joblib")

print("SHAP analysis completed successfully!")

print("\nTop 10 important features:")
for i in top_indices[:10]:
    print(feature_names[i], round(importance[i], 4))

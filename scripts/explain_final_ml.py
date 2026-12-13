
import os
import json
import joblib
import shap
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ML = "data/ml/validated"
OUT = "docs/shap_validated"

os.makedirs(OUT, exist_ok=True)

print("=== Final Model Explainability ===")

# Load validated artifacts
pipeline = joblib.load(f"{ML}/base_pipeline.joblib")
data = joblib.load(f"{ML}/validation_split.joblib")

preprocessor = pipeline.named_steps["preprocessor"]
model = pipeline.named_steps["classifier"]

X_train = preprocessor.transform(data["X_train"])
X_test = preprocessor.transform(data["X_test"])

names = preprocessor.get_feature_names_out().tolist()

# Calculate SHAP values
background = shap.sample(X_train, 100, random_state=42)

explainer = shap.LinearExplainer(model, background)
explanation = explainer(X_test)
explanation.feature_names = names

values = explanation.values

# Summary plot
shap.plots.beeswarm(explanation, max_display=20, show=False)
plt.savefig(f"{OUT}/shap_summary.png",
            dpi=150, bbox_inches="tight")
plt.close()

# Global importance
shap.plots.bar(explanation, max_display=20, show=False)
plt.savefig(f"{OUT}/shap_bar.png",
            dpi=150, bbox_inches="tight")
plt.close()

# Individual explanations
for i in range(5):
    shap.plots.waterfall(explanation[i], show=False)
    plt.savefig(f"{OUT}/shap_waterfall_{i}.png",
                dpi=150, bbox_inches="tight")
    plt.close()

# Feature importance
importance = np.abs(values).mean(axis=0)
order = np.argsort(importance)[::-1]

summary = {
    "model": "Logistic Regression",
    "explained_model": "Uncalibrated base pipeline",
    "output_scale": "log_odds",
    "test_samples": len(X_test),
    "feature_count": len(names),
    "feature_importance": [
        {
            "feature": names[i],
            "importance": float(importance[i])
        }
        for i in order
    ]
}

with open(f"{OUT}/shap_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

joblib.dump({
    "shap_values": values,
    "base_values": explanation.base_values,
    "X_test": X_test,
    "feature_names": names
}, f"{ML}/shap_explanations.joblib")

print("\nTop 10 features:")
for i in order[:10]:
    print(names[i], round(importance[i], 4))

print("\nFinal SHAP completed successfully!")
print("Outputs:", OUT)

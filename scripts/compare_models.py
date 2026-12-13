import os
import json
import joblib
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from sklearn.metrics import (roc_curve, precision_recall_curve, auc, 
                             RocCurveDisplay, PrecisionRecallDisplay, 
                             ConfusionMatrixDisplay)

MODELS_DIR = 'data/ml/models'
VIZ_DIR = 'docs/ml_viz'
os.makedirs(VIZ_DIR, exist_ok=True)

model_files = {
    'Dummy': 'dummy_classifier',
    'LogisticRegression': 'logistic_regression',
    'DecisionTree': 'decision_tree',
    'RandomForest': 'random_forest',
    'XGBoost': 'xgboost'
}

# Load all metrics
all_metrics = {}
for name, fname in model_files.items():
    path = os.path.join(MODELS_DIR, f'{fname}_metrics.json')
    if os.path.exists(path):
        with open(path, 'r') as f:
            all_metrics[name] = json.load(f)

print("=== Model Comparison ===\n")
comparison_rows = []
for name, m in all_metrics.items():
    comparison_rows.append({
        'model': name,
        'cv_pr_auc': m.get('cv_pr_auc_mean', m.get('pr_auc')),
        'test_pr_auc': m['pr_auc'],
        'test_roc_auc': m['roc_auc'],
        'test_f1': m['f1'],
        'test_precision': m['precision'],
        'test_recall': m['recall'],
        'test_accuracy': m['accuracy']
    })
    print(f"{name:20s} | CV PR-AUC: {m.get('cv_pr_auc_mean', float('nan')):.4f} | Test PR-AUC: {m['pr_auc']:.4f} | ROC-AUC: {m['roc_auc']:.4f} | F1: {m['f1']:.4f}")

# Select best model by test PR-AUC
best_model_name = max(comparison_rows, key=lambda r: r['test_pr_auc'])['model']
best_file = model_files[best_model_name]
print(f"\nBest model by Test PR-AUC: {best_model_name}")

# Save comparison summary
summary = {
    'generated_at': datetime.now().isoformat(),
    'model_comparison': comparison_rows,
    'best_model': best_model_name,
    'selection_metric': 'test_pr_auc',
    'note': 'All metrics computed on held-out test set; CV metrics from training folds only'
}
with open('data/ml/model_comparison.json', 'w') as f:
    json.dump(summary, f, indent=2)
print("Saved: data/ml/model_comparison.json")

# Save best pipeline metadata
best_meta = {
    'best_model': best_model_name,
    'best_model_file': f'{best_file}.joblib',
    'test_pr_auc': all_metrics[best_model_name]['pr_auc'],
    'selected_at': datetime.now().isoformat()
}
with open('data/ml/best_model.json', 'w') as f:
    json.dump(best_meta, f, indent=2)
print("Saved: data/ml/best_model.json")

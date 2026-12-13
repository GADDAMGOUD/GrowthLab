import os
import joblib
import json
import numpy as np
from datetime import datetime
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             f1_score, roc_auc_score, average_precision_score,
                             confusion_matrix)

print("=== Model 2: Logistic Regression ===")
start = datetime.now()

data = joblib.load('data/ml/train_test_split.joblib')
X_train, X_test = data['X_train'], data['X_test']
y_train, y_test = data['y_train'], data['y_test']

# Stratified CV on training set
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
model = LogisticRegression(max_iter=2000, class_weight='balanced', random_state=42)

print("Running 5-fold stratified CV on training set...")
cv_pr_auc = cross_val_score(model, X_train, y_train, cv=cv, scoring='average_precision', n_jobs=-1)
cv_roc_auc = cross_val_score(model, X_train, y_train, cv=cv, scoring='roc_auc', n_jobs=-1)
print(f"CV PR-AUC: {cv_pr_auc.mean():.4f} +/- {cv_pr_auc.std():.4f}")
print(f"CV ROC-AUC: {cv_roc_auc.mean():.4f} +/- {cv_roc_auc.std():.4f}")

# Fit on full training set
print("Fitting on full training set...")
model.fit(X_train, y_train)

# Evaluate on test set
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

metrics = {
    'model': 'LogisticRegression',
    'cv_pr_auc_mean': float(cv_pr_auc.mean()),
    'cv_pr_auc_std': float(cv_pr_auc.std()),
    'cv_roc_auc_mean': float(cv_roc_auc.mean()),
    'cv_roc_auc_std': float(cv_roc_auc.std()),
    'accuracy': float(accuracy_score(y_test, y_pred)),
    'precision': float(precision_score(y_test, y_pred, zero_division=0)),
    'recall': float(recall_score(y_test, y_pred, zero_division=0)),
    'f1': float(f1_score(y_test, y_pred, zero_division=0)),
    'roc_auc': float(roc_auc_score(y_test, y_prob)),
    'pr_auc': float(average_precision_score(y_test, y_prob)),
    'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
    'training_time_seconds': (datetime.now() - start).total_seconds()
}

os.makedirs('data/ml/models', exist_ok=True)
joblib.dump(model, 'data/ml/models/logistic_regression.joblib')
with open('data/ml/models/logistic_regression_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"Test Accuracy: {metrics['accuracy']:.4f}")
print(f"Test PR-AUC: {metrics['pr_auc']:.4f} | ROC-AUC: {metrics['roc_auc']:.4f}")
print(f"Test F1: {metrics['f1']:.4f}")
print(f"Time: {metrics['training_time_seconds']:.2f}s")
print("Saved: data/ml/models/logistic_regression.joblib")

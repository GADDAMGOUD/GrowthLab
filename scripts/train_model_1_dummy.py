import os
import joblib
import json
import numpy as np
from datetime import datetime
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             f1_score, roc_auc_score, average_precision_score,
                             confusion_matrix)

print("=== Model 1: Dummy Classifier (Baseline) ===")
start = datetime.now()

# Load split
data = joblib.load('data/ml/train_test_split.joblib')
X_train, X_test = data['X_train'], data['X_test']
y_train, y_test = data['y_train'], data['y_test']

print(f"Train: {X_train.shape} | Test: {X_test.shape}")
print(f"Train positive rate: {y_train.mean():.4f}")

# Train
model = DummyClassifier(strategy='stratified', random_state=42)
model.fit(X_train, y_train)
print("Model trained.")

# Evaluate
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

metrics = {
    'model': 'DummyClassifier',
    'accuracy': float(accuracy_score(y_test, y_pred)),
    'precision': float(precision_score(y_test, y_pred, zero_division=0)),
    'recall': float(recall_score(y_test, y_pred, zero_division=0)),
    'f1': float(f1_score(y_test, y_pred, zero_division=0)),
    'roc_auc': float(roc_auc_score(y_test, y_prob)),
    'pr_auc': float(average_precision_score(y_test, y_prob)),
    'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
    'training_time_seconds': (datetime.now() - start).total_seconds()
}

# Save
os.makedirs('data/ml/models', exist_ok=True)
joblib.dump(model, 'data/ml/models/dummy_classifier.joblib')
with open('data/ml/models/dummy_classifier_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"Accuracy: {metrics['accuracy']:.4f}")
print(f"PR-AUC: {metrics['pr_auc']:.4f} | ROC-AUC: {metrics['roc_auc']:.4f}")
print(f"F1: {metrics['f1']:.4f}")
print(f"Time: {metrics['training_time_seconds']:.2f}s")
print("Saved: data/ml/models/dummy_classifier.joblib")

import os
import joblib

ML_DIR = 'data/ml'

print("=== Checking ML Directory ===")
if os.path.exists(ML_DIR):
    files = os.listdir(ML_DIR)
    for f in files:
        path = os.path.join(ML_DIR, f)
        size = os.path.getsize(path)
        print(f"  {f} ({size:,} bytes)")
else:
    print(f"Directory {ML_DIR} does not exist")

# Check train_test_split
split_path = os.path.join(ML_DIR, 'train_test_split.joblib')
if os.path.exists(split_path):
    data = joblib.load(split_path)
    print(f"\ntrain_test_split.joblib:")
    print(f"  X_train: {data['X_train'].shape}")
    print(f"  X_test: {data['X_test'].shape}")
    print(f"  y_train: {data['y_train'].shape}")
    print(f"  y_test: {data['y_test'].shape}")
    print(f"  feature_names: {len(data['feature_names'])}")
else:
    print("\ntrain_test_split.joblib not found")

# Check preprocessing artifacts
artifacts_path = os.path.join(ML_DIR, 'preprocessing_artifacts.joblib')
if os.path.exists(artifacts_path):
    artifacts = joblib.load(artifacts_path)
    print(f"\npreprocessing_artifacts.joblib:")
    print(f"  numerical_features: {len(artifacts['numerical_features'])}")
    print(f"  categorical_features: {len(artifacts['categorical_features'])}")
    print(f"  all_features: {len(artifacts['all_features'])}")
    print(f"  target: {artifacts['target']}")
else:
    print("\npreprocessing_artifacts.joblib not found")

# Check feature metadata
meta_path = os.path.join(ML_DIR, 'feature_metadata.json')
if os.path.exists(meta_path):
    import json
    with open(meta_path, 'r') as f:
        meta = json.load(f)
    print(f"\nfeature_metadata.json:")
    print(f"  numerical_features: {len(meta['numerical_features'])}")
    print(f"  categorical_features: {len(meta['categorical_features'])}")
    print(f"  target: {meta['target']}")

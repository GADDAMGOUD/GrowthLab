import pandas as pd
import numpy as np
import os
import joblib
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

PROC_DIR = 'data/processed'
ML_DIR = 'data/ml'
os.makedirs(ML_DIR, exist_ok=True)

print("Loading data...")
df = pd.read_parquet('data/processed/customer_cleaned.parquet')
print(f"Loaded: {df.shape}")
print(f"Columns: {list(df.columns)}")

# Create features
spend_cols = ['mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold']
freq_cols = ['num_deals_purchases', 'num_web_purchases', 'num_catalog_purchases', 'num_store_purchases']

df['rfm_monetary'] = df[spend_cols].sum(axis=1)
df['rfm_frequency'] = df[freq_cols].sum(axis=1)
df['rfm_recency'] = df['recency']
df['total_children'] = df['kidhome'] + df['teenhome']
cmp_cols = ['accepted_cmp1', 'accepted_cmp2', 'accepted_cmp3', 'accepted_cmp4', 'accepted_cmp5']
df['total_accepted_campaigns'] = df[cmp_cols].sum(axis=1)
df['dt_customer'] = pd.to_datetime(df['dt_customer'], errors='coerce')
ref_date = pd.Timestamp('2014-12-31')
df['tenure_days'] = (ref_date - df['dt_customer']).dt.days
df['age'] = 2014 - df['year_birth']

target = 'response'
# Check actual column names
print(f"Available columns: {list(df.columns)}")

# Handle potential case differences
categorical = []
if 'education' in df.columns:
    categorical.append('education')
elif 'Education' in df.columns:
    categorical.append('Education')

if 'marital_status' in df.columns:
    categorical.append('marital_status')
elif 'Marital_Status' in df.columns:
    categorical.append('Marital_Status')

exclude = [target, 'customer_id', 'dt_customer', 'year_birth'] + categorical
exclude += ['accepted_cmp1', 'accepted_cmp2', 'accepted_cmp3', 'accepted_cmp4', 'accepted_cmp5']
features = [c for c in df.columns if c not in exclude]

numerical = [c for c in features if c not in categorical]

print(f"Categorical: {categorical}")
print(f"Numerical: {numerical}")
print(f"Features: {features}")

X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

num_pipe = Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())])
cat_pipe = Pipeline([('imputer', SimpleImputer(strategy='most_frequent')), ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))])

preprocessor = ColumnTransformer([('num', num_pipe, numerical), ('cat', cat_pipe, categorical)], remainder='drop')

print("Fitting preprocessor...")
X_train_proc = preprocessor.fit_transform(X_train)
X_test_proc = preprocessor.transform(X_test)

joblib.dump({
    'X_train': X_train_proc, 'X_test': X_test_proc,
    'y_train': y_train.values, 'y_test': y_test.values,
    'feature_names': preprocessor.get_feature_names_out().tolist()
}, f'{ML_DIR}/train_test_split.joblib')

artifacts = {
    'preprocessor': preprocessor,
    'numerical_features': numerical,
    'categorical_features': categorical,
    'all_features': features,
    'target': 'response',
    'created_at': datetime.now().isoformat()
}
joblib.dump(artifacts, 'data/ml/preprocessing_artifacts.joblib')

with open('data/ml/feature_metadata.json', 'w') as f:
    import json
    json.dump({'numerical_features': numerical, 'categorical_features': categorical, 'all_features': features, 'target': 'response', 'created_at': datetime.now().isoformat()}, f, indent=2)

print(f"Train: {X_train_proc.shape} | Test: {X_test_proc.shape}")
print("Done!")

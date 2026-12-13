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

# Define features - use lowercase column names from df
categorical_cols = ['education', 'marital_status']
target_col = 'response'

# Exclude columns that shouldn't be features
exclude = [target_col, 'customer_id', 'dt_customer', 'year_birth'] + categorical_cols + ['accepted_cmp1', 'accepted_cmp2', 'accepted_cmp3', 'accepted_cmp4', 'accepted_cmp5']
numerical_cols = [c for c in df.columns if c not in exclude and c != target_col and df[c].dtype in ['int64', 'float64', 'Int64']]

print(f"Categorical: {categorical_cols}")
print(f"Numerical ({len(numerical_cols)}): {numerical_cols}")

# Prepare X and y
X = df[categorical_cols + numerical_cols].copy()
y = df[target].copy()

print(f"X columns: {list(X.columns)}")
print(f"X dtypes:\n{X.dtypes}")

# Train-test split
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Build preprocessor using column INDEXES instead of names to avoid name mismatch
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# Get column indices
cat_indices = [X.columns.get_loc(c) for c in categorical_cols]
num_indices = [X.columns.get_loc(c) for c in numerical_cols]

print(f"Cat indices: {cat_indices}")
print(f"Num indices: {num_indices}")

num_pipe = Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())])
cat_pipe = Pipeline([('imputer', SimpleImputer(strategy='most_frequent')), ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))])

preprocessor = ColumnTransformer([
    ('num', num_pipe, num_indices),
    ('cat', cat_pipe, cat_indices)
], remainder='drop')

print("Fitting preprocessor...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print("Fitting preprocessor...")
X_train_proc = preprocessor.fit_transform(X_train)
X_test_proc = preprocessor.transform(X_test)

print(f"Train: {X_train_proc.shape} | Test: {X_test_proc.shape}")

# Save artifacts
import os
import joblib
from datetime import datetime

ML_DIR = 'data/ml'
os.makedirs(ML_DIR, exist_ok=True)

joblib.dump({
    'X_train': X_train_proc, 'X_test': X_test_proc,
    'y_train': y_train.values, 'y_test': y_test.values,
    'feature_names': preprocessor.get_feature_names_out().tolist()
}, 'data/ml/train_test_split.joblib')

joblib.dump(preprocessor, 'data/ml/preprocessing_artifacts.joblib')

with open('data/ml/feature_metadata.json', 'w') as f:
    import json
    json.dump({'numerical_features': numerical_cols, 'categorical_features': categorical_cols, 'all_features': categorical_cols + numerical_cols, 'target': 'response', 'created_at': datetime.now().isoformat()}, f, indent=2)

print(f"Train: {X_train_proc.shape} | Test: {X_test_proc.shape}")
print("Done!")

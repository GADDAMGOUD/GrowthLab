import pandas as pd
import os

print("=== Checking Data ===")
df = pd.read_parquet('data/processed/customer_cleaned.parquet')
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Target distribution: {df['response'].value_counts().to_dict()}")

print("\n=== Checking ML Dir ===")
if os.path.exists('data/ml'):
    print(f"ML dir contents: {os.listdir('data/ml')}")
else:
    print("ML dir does not exist")

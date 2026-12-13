import pandas as pd

print("=== Checking AB Parquet ===")
df_ab = pd.read_parquet('data/processed/ab_cleaned.parquet')
print(f"Shape: {df_ab.shape}")
print(f"Columns: {list(df_ab.columns)}")
print(f"Dtypes:\n{df_ab.dtypes}")
print()

print("=== Checking Customer Parquet ===")
df_cust = pd.read_parquet('data/processed/customer_cleaned.parquet')
print(f"Shape: {df_cust.shape}")
print(f"Columns: {list(df_cust.columns)}")
print(f"Dtypes:\n{df_cust.dtypes}")

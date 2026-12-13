import pandas as pd
import json
import os

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'

print("=== Checking EDA Output ===\n")

# Check visualizations
print("Visualizations generated:")
for f in os.listdir(OUTPUT_DIR):
    if f.endswith('.png'):
        size = os.path.getsize(os.path.join(OUTPUT_DIR, f))
        print(f"  {f} ({size:,} bytes)")

# Check summary
summary_path = os.path.join(OUTPUT_DIR, 'eda_summary.json')
if os.path.exists(summary_path):
    with open(summary_path, 'r') as f:
        summary = json.load(f)
    print(f"\nEDA Summary exists: {summary_path}")
    print(f"Keys: {list(summary.keys())}")
    if 'key_insights' in summary:
        print("\nA/B Insights:")
        for i in summary['key_insights']['ab_testing']:
            print(f"  • {i}")
        print("\nCustomer Insights:")
        for i in summary['key_insights']['customer_personality']:
            print(f"  • {i}")
        print("\nLimitations:")
        for l in summary['limitations']:
            print(f"  ⚠ {l}")
else:
    print(f"\nNo summary found at {summary_path}")

# Check data shapes
df_ab = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
df_cust = pd.read_parquet(f'{PROC_DIR}/customer_cleaned.parquet')
print(f"\nData shapes:")
print(f"  A/B: {df_ab.shape}")
print(f"  Customer: {df_cust.shape}")

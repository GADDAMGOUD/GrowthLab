import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json
import numpy as np

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

df = pd.read_parquet(f'{PROC_DIR}/customer_cleaned.parquet')
spend_cols = ['mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold']
df['total_spending'] = df[spend_cols].sum(axis=1)
df['age'] = 2014 - df['year_birth']

# Age Distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['age'], bins=30, kde=True)
plt.title('Customer Age Distribution', fontsize=14)
plt.xlabel('Age', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_age_dist.png')
plt.close()

print("Age distribution chart saved.")

# Load AB stats
ab_stats = {
    'total_users': 588101,
    'conversion_rate': 0.025239,
    'ad_users': 564577,
    'psa_users': 23524,
    'ad_conversion': 0.025547,
    'psa_conversion': 0.017854
}

cust_stats = {
    'total_customers': len(df),
    'response_rate': df['response'].mean(),
    'response_accepted': int(df['response'].sum()),
    'response_declined': int((df['response'] == 0).sum()),
    'income_missing': int(df['income'].isna().sum()),
    'avg_income': float(df['income'].mean()),
    'avg_total_spending': float(df['total_spending'].mean()),
    'avg_recency': float(df['recency'].mean())
}

summary = {
    'marketing_AB': ab_stats,
    'marketing_campaign': cust_stats,
    'key_insights': {
        'ab_testing': [
            f"Overall conversion rate: {ab_stats['conversion_rate']:.4%}",
            f"Treatment (ad) conversion: {ab_stats['ad_conversion']:.4%} vs Control (psa): {ab_stats['psa_conversion']:.4%}",
            f"Observed lift: {ab_stats['ad_conversion'] - ab_stats['psa_conversion']:.4%} absolute ({(ab_stats['ad_conversion'] - ab_stats['psa_conversion']) / ab_stats['psa_conversion']:.1%} relative)",
            "Sample ratio: 96% ad vs 4% psa (potential SRM concern)"
        ],
        'customer_personality': [
            f"Campaign response rate: {cust_stats['response_rate']:.2%}",
            f"Income missing: {cust_stats['income_missing']} customers ({cust_stats['income_missing']/cust_stats['total_customers']*100:.1f}%)",
            f"Average income: ${cust_stats['avg_income']:,.0f}",
            f"Average total spending: ${cust_stats['avg_total_spending']:,.0f}",
            f"Average recency: {cust_stats['avg_recency']:.0f} days",
            "Wines dominate spending category"
        ]
    },
    'limitations': [
        "A/B dataset: 96:4 allocation imbalance requires SRM check before causal claims",
        "A/B dataset: 'total_ads' is post-experiment exposure (potential reverse causality)",
        "Customer dataset: 24 missing income values (1.1%) retained for training-time imputation",
        "Customer dataset: 3 records with unrealistic birth years removed",
        "Both datasets: Observational associations, not causal evidence"
    ]
}

with open(f'{OUTPUT_DIR}/eda_summary.json', 'w') as f:
    json.dump(summary, f, indent=2, default=str)

print(f"Summary saved: {OUTPUT_DIR}/eda_summary.json")

print("\n" + "="*60)
print("EDA COMPLETE - KEY INSIGHTS")
print("="*60)
print("\nA/B Testing:")
for insight in summary['key_insights']['ab_testing']:
    print(f"  • {insight}")
print("\nCustomer Personality:")
for insight in summary['key_insights']['customer_personality']:
    print(f"  • {insight}")
print("\nLimitations:")
for lim in summary['limitations']:
    print(f"  ⚠ {lim}")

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

# 5. Response by Total Spending
plt.figure(figsize=(10, 6))
sns.boxplot(x='response', y='total_spending', data=df)
plt.title('Total Spending by Campaign Response', fontsize=14)
plt.xlabel('Response (0=Declined, 1=Accepted)', fontsize=12)
plt.ylabel('Total Spending ($)', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_spending_by_response.png')
plt.close()

# 6. Recency Distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['recency'], bins=30, kde=True)
plt.title('Recency Distribution (Days Since Last Purchase)', fontsize=14)
plt.xlabel('Days Since Last Purchase', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_recency_dist.png')
plt.close()

# 7. Web Visits per Month
plt.figure(figsize=(10, 6))
sns.histplot(df['num_web_visits_month'], bins=20, kde=True)
plt.title('Web Visits per Month Distribution', fontsize=14)
plt.xlabel('Web Visits/Month', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_web_visits_dist.png')
plt.close()

# 8. Correlation Heatmap
plt.figure(figsize=(14, 12))
numeric_cols = df.select_dtypes(include=[np.number]).columns
corr = df[numeric_cols].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=False, cmap='RdBu_r', center=0, 
            square=True, linewidths=0.5, cbar_kws={'shrink': 0.8})
plt.title('Correlation Heatmap (Numeric Features)', fontsize=14)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_correlation_heatmap.png')
plt.close()

# 9. Response by Purchase Channel
channel_cols = ['num_web_purchases', 'num_store_purchases', 'num_catalog_purchases', 'num_deals_purchases']
for col in channel_cols:
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='response', y=col, data=df)
    plt.title(f'{col} by Campaign Response', fontsize=14)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/cust_{col}_by_response.png')
    plt.close()

# 10. Age Distribution
df['age'] = 2014 - df['year_birth']
plt.figure(figsize=(10, 6))
sns.histplot(df['age'], bins=30, kde=True)
plt.title('Customer Age Distribution', fontsize=14)
plt.xlabel('Age', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_age_dist.png')
plt.close()

print("Customer EDA Part 2 completed.")

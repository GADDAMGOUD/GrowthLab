import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json
import numpy as np

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

print("=== Analyzing Customer Personality Data ===")
df = pd.read_parquet(f'{PROC_DIR}/customer_cleaned.parquet')

# 1. Response Rate by Education
plt.figure(figsize=(10, 6))
edu_order = df.groupby('education')['response'].mean().sort_values(ascending=False).index
sns.barplot(x='education', y='response', data=df, order=edu_order, errorbar=('ci', 95))
plt.title('Response Rate by Education Level (95% CI)', fontsize=14)
plt.ylabel('Response Rate (Accepted)', fontsize=12)
plt.xlabel('Education', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_response_education.png')
plt.close()

# 2. Income Distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['income'].dropna(), bins=50, kde=True)
plt.title('Income Distribution (Missing: 24)', fontsize=14)
plt.xlabel('Income ($)', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_income_dist.png')
plt.close()

# 3. Response by Marital Status
plt.figure(figsize=(10, 6))
mar_order = df.groupby('marital_status')['response'].mean().sort_values(ascending=False).index
sns.barplot(x='marital_status', y='response', data=df, order=mar_order, errorbar=('ci', 95))
plt.title('Response Rate by Marital Status (95% CI)', fontsize=14)
plt.ylabel('Response Rate', fontsize=12)
plt.xlabel('Marital Status', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_response_marital.png')
plt.close()

# 4. Spending by Category
spend_cols = ['mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold']
spend_data = df[spend_cols].sum().sort_values(ascending=False)

plt.figure(figsize=(10, 6))
sns.barplot(x=spend_data.values, y=spend_data.index)
plt.title('Total Spending by Product Category', fontsize=14)
plt.xlabel('Total Amount ($)', fontsize=12)
plt.ylabel('Category', fontsize=12)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/cust_spending_by_category.png')
plt.close()

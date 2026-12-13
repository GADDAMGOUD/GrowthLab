import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json

# Setup
PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Set style
sns.set_theme(style="whitegrid")

def eda_ab_testing():
    print("=== Analyzing A/B Testing Data ===")
    df = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
    
    # 1. Conversion by Group
    plt.figure(figsize=(8, 6))
    sns.barplot(x='test_group', y='converted', data=df, errorbar=None)
    plt.title('Conversion Rate by Test Group')
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_rate.png')
    
    # 2. Conversion by Day
    plt.figure(figsize=(10, 6))
    order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    sns.barplot(x='most_ads_day', y='converted', data=df, order=order, errorbar=None)
    plt.title('Conversion Rate by Day')
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_day.png')
    
    print("A/B EDA completed.")

def eda_customer():
    print("=== Analyzing Customer Personality Data ===")
    df = pd.read_parquet(f'{PROC_DIR}/customer_cleaned.parquet')
    
    # 1. Response by Education
    plt.figure(figsize=(10, 6))
    sns.barplot(x='education_normalized', y='response', data=df, errorbar=None)
    plt.title('Response Rate by Education')
    plt.savefig(f'{OUTPUT_DIR}/cust_response_education.png')
    
    # 2. Income Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['income'].dropna(), kde=True)
    plt.title('Income Distribution')
    plt.savefig(f'{OUTPUT_DIR}/cust_income_dist.png')
    
    print("Customer EDA completed.")

if __name__ == "__main__":
    eda_ab_testing()
    eda_customer()

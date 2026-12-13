import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json
import numpy as np

# Setup
PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

def eda_ab_testing():
    print("=== Analyzing A/B Testing Data ===")
    df = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
    
    # Remove unnamed index if exists
    if 'Unnamed: 0' in df.columns:
        df = df.drop('Unnamed: 0', axis=1)
    
    # 1. Conversion Rate by Group
    plt.figure(figsize=(8, 6))
    sns.barplot(x='test_group', y='converted', data=df, errorbar=('ci', 95))
    plt.title('Conversion Rate by Test Group (95% CI)', fontsize=14)
    plt.ylabel('Conversion Rate', fontsize=12)
    plt.xlabel('Test Group', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_rate.png')
    plt.close()
    
    # 2. Conversion by Day
    plt.figure(figsize=(10, 6))
    order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    sns.barplot(x='most_ads_day', y='converted', data=df, order=order, errorbar=('ci', 95))
    plt.title('Conversion Rate by Day of Week (95% CI)', fontsize=14)
    plt.ylabel('Conversion Rate', fontsize=12)
    plt.xlabel('Day', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_day.png')
    plt.close()
    
    # 3. Total Ads Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['total_ads'], bins=50, kde=True)
    plt.title('Distribution of Total Ads Exposure', fontsize=14)
    plt.xlabel('Total Ads Viewed', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_total_ads_dist.png')
    plt.close()
    
    # 4. Conversion by Total Ads (binned)
    plt.figure(figsize=(10, 6))
    df['ads_bin'] = pd.cut(df['total_ads'], bins=[0, 5, 15, 40, 100, 2100], 
                           labels=['1-5', '6-15', '16-40', '41-100', '100+'])
    sns.barplot(x='ads_bin', y='converted', data=df, errorbar=('ci', 95))
    plt.title('Conversion Rate by Ad Exposure Level', fontsize=14)
    plt.ylabel('Conversion Rate', fontsize=12)
    plt.xlabel('Total Ads Bucket', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_by_exposure.png')
    plt.close()
    
    # 5. Conversion by Hour
    plt.figure(figsize=(10, 6))
    hour_order = list(range(0, 24))
    sns.barplot(x='most_ads_hour', y='converted', data=df, order=hour_order, errorbar=('ci', 95))
    plt.title('Conversion Rate by Peak Ad Hour (95% CI)', fontsize=14)
    plt.ylabel('Conversion Rate', fontsize=12)
    plt.xlabel('Hour of Day (0-23)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_hour.png')
    plt.close()
    
    # 6. Group comparison: Conversion by Day (faceted)
    plt.figure(figsize=(14, 6))
    g = sns.catplot(data=df, x='most_ads_day', y='converted', hue='test_group', 
                    kind='bar', order=order, errorbar=('ci', 95), height=5, aspect=1.5)
    g.fig.suptitle('Conversion Rate by Day and Test Group', fontsize=14, y=1.02)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/ab_conversion_day_by_group.png')
    plt.close()
    
    print("A/B EDA completed.")
    return {
        'total_users': len(df),
        'conversion_rate': df['converted'].mean(),
        'ad_users': len(df[df['test_group'] == 'ad']),
        'psa_users': len(df[df['test_group'] == 'psa']),
        'ad_conversion': df[df['test_group'] == 'ad']['converted'].mean(),
        'psa_conversion': df[df['test_group'] == 'psa']['converted'].mean()
    }

def eda_customer():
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
    
    # 5. Response by Total Spending
    df['total_spending'] = df[spend_cols].sum(axis=1)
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
    
    # 8. Correlation Heatmap (numeric only)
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
    df['age'] = 2014 - df['year_birth']  # Approximate age based on dataset reference year
    plt.figure(figsize=(10, 6))
    sns.histplot(df['age'], bins=30, kde=True)
    plt.title('Customer Age Distribution', fontsize=14)
    plt.xlabel('Age', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/cust_age_dist.png')
    plt.close()
    
    print("Customer EDA completed.")
    return {
        'total_customers': len(df),
        'response_rate': df['response'].mean(),
        'response_accepted': int(df['response'].sum()),
        'response_declined': int((df['response'] == 0).sum()),
        'income_missing': int(df['income'].isna().sum()),
        'avg_income': float(df['income'].mean()),
        'avg_total_spending': float(df['total_spending'].mean()),
        'avg_recency': float(df['recency'].mean())
    }

def generate_summary(ab_stats, cust_stats):
    print("\n=== Generating EDA Summary ===")
    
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
    return summary

if __name__ == "__main__":
    ab = eda_ab_testing()
    cust = eda_customer()
    summary = generate_summary(ab, cust)
    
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


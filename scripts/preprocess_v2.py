"""
GrowthLab — Enhanced Dataset Preprocessing Pipeline
===================================================
Performs data cleaning, transformation, and feature engineering, saving results as Parquet.
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime

RAW_DIR = 'data/raw'
PROC_DIR = 'data/processed'

def clean_marketing_ab():
    print("\n=== Cleaning marketing_AB.csv ===\n")
    df = pd.read_csv(f'{RAW_DIR}/marketing_AB.csv')
    
    # 1. Drop unnamed index column
    if df.columns.size > 0 and str(df.columns[0]).strip() == '':
        df = df.drop(df.columns[0], axis=1)
        print("[1] Dropped unnamed index column")
    
    # 2. Column renames
    df.columns = df.columns.str.strip()
    if 'user id' in df.columns:
        df = df.rename(columns={'user id': 'user_id'})
    if 'most ads day' in df.columns:
        df = df.rename(columns={'most ads day': 'most_ads_day'})
    if 'most ads hour' in df.columns:
        df = df.rename(columns={'most ads hour': 'most_ads_hour'})
    
    # 3. Type conversions
    print("[2] Converting data types...")
    df['user_id'] = pd.to_numeric(df['user_id'], errors='coerce')
    df['total_ads'] = pd.to_numeric(df['total_ads'], errors='coerce')
    df['test_group'] = df['test_group'].astype('category')
    df['converted'] = df['converted'].astype(bool)
    df['most_ads_day'] = df['most_ads_day'].astype('category')
    df['most_ads_hour'] = pd.to_numeric(df['most_ads_hour'], errors='coerce').astype('Int64')
    
    # 4. Validate unique user IDs
    unique_users = df['user_id'].nunique()
    print(f"    Unique user IDs: {unique_users:,} / {len(df):,} rows")
    if unique_users != len(df):
        print(f"    ⚠ {len(df) - unique_users} duplicate user IDs")
    else:
        print("    ✓ All user IDs unique")
    
    # 5. Create derived features
    print("\n[3] Creating derived features...")
    max_ads_limit = 206
    df['ads_pressure'] = np.minimum(df['total_ads'] / max_ads_limit, 1.0)
    
    df['exposure_level'] = pd.cut(
        df['total_ads'],
        bins=[0, 5, 15, 40, float('inf')],
        labels=['Low', 'Medium', 'High', 'Severe']
    )
    
    df['weekend_ads'] = df['most_ads_day'].isin(['Saturday', 'Sunday']).astype('int8')
    
    df['hour_of_day'] = df['most_ads_hour'].copy()
    df['active_hour_range'] = pd.cut(
        df['hour_of_day'],
        bins=[-1, 7, 12, 17, 24],
        labels=['Night', 'Morning', 'Afternoon', 'Evening']
    )
    
    df['age_bucket_ads'] = pd.cut(
        df['total_ads'],
        bins=[-1, 10, 30, 60, float('inf')],
        labels=['Low Exposure', 'Moderate Exposure', 'High Exposure', 'Severe Exposure']
    )
    
    print("    ✓ Created 6 derived features")
    
    # 6. Conversion stats
    converted_true = (df['converted'] == True).sum()
    converted_false = (df['converted'] == False).sum()
    conversion_rate = converted_true / len(df) * 100
    print(f"\n[4] Conversion Distribution:")
    print(f"    Converted (True):  {converted_true:,} ({conversion_rate:.2f}%)")
    print(f"    Converted (False): {converted_false:,} ({(100-conversion_rate):.2f}%)")
    
    ad_stats = df[df['test_group'] == 'ad']
    psa_stats = df[df['test_group'] == 'psa']
    print(f"\n[5] Group Stats:")
    print(f"    ad group: {len(ad_stats):,} rows, {ad_stats['converted'].mean():.4%}")
    print(f"    psa group: {len(psa_stats):,} rows, {psa_stats['converted'].mean():.4%}")
    
    df.to_parquet(f'{PROC_DIR}/ab_cleaned.parquet', index=False)
    print(f"\n[6] Saved to {PROC_DIR}/ab_cleaned.parquet | Shape: {df.shape}")
    
    return {
        'dataset': 'marketing_AB.csv',
        'final_shape': df.shape,
        'unique_users': unique_users,
        'converted_rate': conversion_rate,
        'ad_total': len(ad_stats),
        'psa_total': len(psa_stats)
    }
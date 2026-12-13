"""
GrowthLab — Phase 4/5: Customer ML Preprocessing Pipeline
=========================================================
Leakage-safe feature engineering and preprocessing for campaign response prediction.
"""
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

PROC_DIR = 'data/processed'
ML_DIR = 'data/ml'
os.makedirs(ML_DIR, exist_ok=True)

def load_and_prepare_customer_data():
    """Load cleaned customer data and prepare for ML pipeline."""
    print("=== Loading Customer Data for ML ===\n")
    df = pd.read_parquet(f'{PROC_DIR}/customer_cleaned.parquet')
    print(f"Loaded {df.shape[0]} rows × {df.shape[1]} columns")
    return df

def create_features(df):
    """Create derived features (pre-split, leakage-safe)."""
    print("\n=== Creating Derived Features ===\n")
    df = df.copy()
    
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
    df['tenure_months'] = df['tenure_days'] / 30.44
    
    df['age'] = 2014 - df['year_birth']
    df['web_visits_per_month'] = df['num_web_visits_month']
    
    spend_cols = ['mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold']
    for col in spend_cols:
        df[f'{col}_ratio'] = np.where(df['rfm_monetary'] > 0, df[col] / df['rfm_monetary'], 0)
    
    print(f"Created {df.shape[1] - 27} new features")
    return df

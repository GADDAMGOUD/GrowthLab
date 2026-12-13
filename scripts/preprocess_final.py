"""
GrowthLab — Final Preprocessing Pipeline
=========================================
Complete reproducible preprocessing for both datasets.
"""
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

RAW_DIR = 'data/raw'
PROC_DIR = 'data/processed'

def clean_marketing_ab():
    print("\n=== Processing marketing_AB.csv ===\n")
    df = pd.read_csv(f'{RAW_DIR}/marketing_AB.csv')
    
    # 1. Drop unnamed index column
    if df.columns.size > 0 and str(df.columns[0]).strip() == '':
        df = df.drop(df.columns[0], axis=1)
        print("[1] Dropped unnamed index column")
    
    # 2. Standardize column names
    df.columns = df.columns.str.strip()
    df = df.rename(columns={
        'user id': 'user_id',
        'test group': 'test_group',
        'most ads day': 'most_ads_day',
        'most ads hour': 'most_ads_hour',
        'total ads': 'total_ads'
    })
    
    # 3. Type conversions
    print("[2] Converting data types...")
    df['user_id'] = pd.to_numeric(df['user_id'], errors='coerce')
    df['total_ads'] = pd.to_numeric(df['total_ads'], errors='coerce')
    df['test_group'] = df['test_group'].astype('category')
    df['converted'] = df['converted'].astype(bool)
    df['most_ads_day'] = df['most_ads_day'].astype('category')
    df['most_ads_hour'] = pd.to_numeric(df['most_ads_hour'], errors='coerce').astype('Int64')
    
    # 4. Verify unique IDs
    unique_users = df['user_id'].nunique()
    dup_users = len(df) - unique_users
    print(f"    Unique user IDs: {unique_users:,} / {len(df):,} rows")
    if dup_users > 0:
        print(f"    ⚠ {dup_users} duplicate user IDs")
    else:
        print("    ✓ All user IDs unique")
    
    # 5. Conversion counts
    conv_true = int((df['converted'] == True).sum())
    conv_false = int((df['converted'] == False).sum())
    rate = conv_true / len(df) * 100
    print(f"\n[3] Conversion counts:")
    print(f"    Converted True:  {conv_true:,} ({rate:.4f}%)")
    print(f"    Converted False: {conv_false:,} ({100-rate:.4f}%)")
    
    # 6. Group stats
    ad = df[df['test_group'] == 'ad']
    psa = df[df['test_group'] == 'psa']
    print(f"\n[4] Group statistics:")
    print(f"    ad:  {len(ad):,} users, {int(ad['converted'].sum()):,} conversions ({ad['converted'].mean():.4%})")
    print(f"    psa: {len(psa):,} users, {int(psa['converted'].sum()):,} conversions ({psa['converted'].mean():.4%})")
    
    # 7. Save
    df.to_parquet(f'{PROC_DIR}/ab_cleaned.parquet', index=False)
    print(f"\n[5] Saved: {PROC_DIR}/ab_cleaned.parquet | Shape: {df.shape}")
    
    return {
        'dataset': 'marketing_AB.csv',
        'rows': len(df),
        'columns': list(df.columns),
        'unique_users': int(unique_users),
        'dup_users': int(dup_users),
        'conversion_rate': round(rate, 4),
        'ad_count': int(len(ad)),
        'psa_count': int(len(psa)),
        'ad_conversions': int(ad['converted'].sum()),
        'psa_conversions': int(psa['converted'].sum())
    }

def clean_marketing_campaign():
    print("\n=== Processing marketing_campaign.csv ===\n")
    df = pd.read_csv(f'{RAW_DIR}/marketing_campaign.csv', sep='\t')
    
    # 1. Drop zero-variance columns
    cols_to_drop = ['Z_CostContact', 'Z_Revenue']
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns])
    print(f"[1] Dropped zero-variance columns: {cols_to_drop}")
    
    # 2. Standardize column names
    df.columns = df.columns.str.strip()
    df = df.rename(columns={
        'ID': 'customer_id',
        'Year_Birth': 'year_birth',
        'Education': 'education',
        'Marital_Status': 'marital_status',
        'Income': 'income',
        'Kidhome': 'kidhome',
        'Teenhome': 'teenhome',
        'Dt_Customer': 'dt_customer',
        'Recency': 'recency',
        'MntWines': 'mnt_wines',
        'MntFruits': 'mnt_fruits',
        'MntMeatProducts': 'mnt_meat',
        'MntFishProducts': 'mnt_fish',
        'MntSweetProducts': 'mnt_sweet',
        'MntGoldProds': 'mnt_gold',
        'NumDealsPurchases': 'num_deals_purchases',
        'NumWebPurchases': 'num_web_purchases',
        'NumCatalogPurchases': 'num_catalog_purchases',
        'NumStorePurchases': 'num_store_purchases',
        'NumWebVisitsMonth': 'num_web_visits_month',
        'AcceptedCmp1': 'accepted_cmp1',
        'AcceptedCmp2': 'accepted_cmp2',
        'AcceptedCmp3': 'accepted_cmp3',
        'AcceptedCmp4': 'accepted_cmp4',
        'AcceptedCmp5': 'accepted_cmp5',
        'Complain': 'complain',
        'Response': 'response'
    })
    
    # 3. Filter unrealistic birth years (retain missing for pipeline)
    print("[2] Filtering unrealistic birth years (Year_Birth < 1940)...")
    before = len(df)
    df = df[df['year_birth'] >= 1940]
    filtered = before - len(df)
    print(f"    Filtered {filtered} records")
    
    # 4. Convert dt_customer to datetime
    print("[3] Converting Dt_Customer to datetime...")
    df['dt_customer'] = pd.to_datetime(df['dt_customer'], format='%d-%m-%Y', errors='coerce')
    valid_dates = df['dt_customer'].notna().sum()
    print(f"    Valid dates: {valid_dates:,} / {len(df):,}")
    
    # 5. Convert numeric columns
    print("[4] Converting numeric columns...")
    numeric_cols = ['year_birth', 'income', 'kidhome', 'teenhome', 'recency',
                    'mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold',
                    'num_deals_purchases', 'num_web_purchases', 'num_catalog_purchases', 'num_store_purchases',
                    'num_web_visits_month', 'accepted_cmp1', 'accepted_cmp2', 'accepted_cmp3',
                    'accepted_cmp4', 'accepted_cmp5', 'complain', 'response']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # 6. Verify unique IDs
    unique_cust = df['customer_id'].nunique()
    dup_cust = len(df) - unique_cust
    print(f"\n[5] Unique customer IDs: {unique_cust:,} / {len(df):,} rows")
    if dup_cust > 0:
        print(f"    ⚠ {dup_cust} duplicate customer IDs")
    else:
        print("    ✓ All customer IDs unique")
    
    # 7. Response distribution
    resp_1 = int((df['response'] == 1).sum())
    resp_0 = int((df['response'] == 0).sum())
    resp_rate = resp_1 / len(df) * 100
    print(f"\n[6] Response distribution:")
    print(f"    Accepted (1): {resp_1:,} ({resp_rate:.2f}%)")
    print(f"    Declined (0): {resp_0:,} ({100-resp_rate:.2f}%)")
    
    # 8. Save (Income missing retained for training-time imputation)
    df.to_parquet(f'{PROC_DIR}/customer_cleaned.parquet', index=False)
    print(f"\n[7] Saved: {PROC_DIR}/customer_cleaned.parquet | Shape: {df.shape}")
    print(f"    Income missing: {df['income'].isna().sum()}")
    
    return {
        'dataset': 'marketing_campaign.csv',
        'rows': len(df),
        'columns': list(df.columns),
        'unique_customers': int(unique_cust),
        'dup_customers': int(dup_cust),
        'filtered_birth_years': int(filtered),
        'response_rate': round(resp_rate, 2),
        'response_accepted': resp_1,
        'response_declined': resp_0,
        'income_missing': int(df['income'].isna().sum())
    }

def generate_report(ab_report, cust_report):
    print("\n=== Generating Preprocessing Report ===\n")
    report = {
        'generated_at': datetime.now().isoformat(),
        'marketing_AB': ab_report,
        'marketing_campaign': cust_report,
        'python_env': {
            'pandas': pd.__version__,
            'numpy': np.__version__
        }
    }
    
    report_path = f'{PROC_DIR}/preprocessing_report.json'
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    
    print(f"Report saved: {report_path}")
    return report

if __name__ == "__main__":
    os.makedirs(PROC_DIR, exist_ok=True)
    ab = clean_marketing_ab()
    cust = clean_marketing_campaign()
    report = generate_report(ab, cust)
    
    print("\n" + "="*50)
    print("FINAL PREPROCESSING RESULTS")
    print("="*50)
    print(f"marketing_AB:   {ab['rows']:,} rows × {len(ab['columns'])} cols")
    print(f"  - Unique IDs: {ab['unique_users']:,} | Duplicates: {ab['dup_users']}")
    print(f"  - Conversion: {ab['conversion_rate']:.4f}%")
    print(f"  - ad: {ab['ad_count']:,} ({ab['ad_conversions']:,} conv)")
    print(f"  - psa: {ab['psa_count']:,} ({ab['psa_conversions']:,} conv)")
    print()
    print(f"marketing_campaign: {cust['rows']:,} rows × {len(cust['columns'])} cols")
    print(f"  - Unique IDs: {cust['unique_customers']:,} | Duplicates: {cust['dup_customers']}")
    print(f"  - Response: {cust['response_rate']:.2f}% accepted")
    print(f"  - Income missing: {cust['income_missing']} (retained for training imputation)")
    print(f"  - Filtered birth years: {cust['filtered_birth_years']}")


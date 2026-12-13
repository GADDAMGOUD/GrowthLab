import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/eda_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

df = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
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

print("A/B EDA completed - all charts saved.")

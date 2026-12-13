import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/stat_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

df = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
if 'Unnamed: 0' in df.columns:
    df = df.drop('Unnamed: 0', axis=1)

day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# 1. Total ads distribution by group
plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
sns.histplot(data=df, x='total_ads', hue='test_group', bins=50, alpha=0.5, stat='density', common_norm=False)
plt.title('Total Ads Distribution by Group')
plt.xlim(0, 200)

plt.subplot(1, 2, 2)
sns.boxplot(data=df, x='test_group', y='total_ads')
plt.title('Total Ads by Group (Boxplot)')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/stat_total_ads_dist.png')
plt.close()

# 2. Conversion by exposure level
df['exposure_bin'] = pd.cut(df['total_ads'], 
                            bins=[0, 5, 15, 40, 100, 2100],
                            labels=['1-5', '6-15', '16-40', '41-100', '100+'])
exposure_stats = df.groupby(['exposure_bin', 'test_group'])['converted'].agg(['mean', 'count', 'sum']).reset_index()

plt.figure(figsize=(10, 6))
sns.barplot(data=exposure_stats, x='exposure_bin', y='mean', hue='test_group', errorbar=('ci', 95))
plt.title('Conversion Rate by Ad Exposure Level')
plt.ylabel('Conversion Rate')
plt.xlabel('Total Ads Bucket')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/stat_conversion_exposure.png')
plt.close()

# 3. Conversion by day
plt.figure(figsize=(12, 6))
day_data = df.copy()
day_data['most_ads_day'] = pd.Categorical(day_data['most_ads_day'], categories=day_order, ordered=True)
sns.barplot(data=day_data, x='most_ads_day', y='converted', hue='test_group', errorbar=('ci', 95))
plt.title('Conversion Rate by Day of Week')
plt.ylabel('Conversion Rate')
plt.xlabel('Day')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/stat_conversion_day.png')
plt.close()

# 4. Conversion by hour
plt.figure(figsize=(14, 6))
hour_order = list(range(24))
hour_data = df.copy()
hour_data['most_ads_hour'] = pd.Categorical(hour_data['most_ads_hour'], categories=hour_order, ordered=True)
sns.lineplot(data=hour_data, x='most_ads_hour', y='converted', hue='test_group', errorbar=('ci', 95), marker='o')
plt.title('Conversion Rate by Peak Ad Hour')
plt.ylabel('Conversion Rate')
plt.xlabel('Hour of Day (0-23)')
plt.xticks(range(0, 24))
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/stat_conversion_hour.png')
plt.close()

# 5. Heatmap: Conversion by Day and Hour
plt.figure(figsize=(12, 8))
pivot = df.pivot_table(values='converted', index='most_ads_day', columns='most_ads_hour', aggfunc='mean')
pivot = pivot.reindex(day_order)
sns.heatmap(pivot, annot=True, fmt='.4f', cmap='RdYlGn', center=0.025)
plt.title('Conversion Rate Heatmap: Day vs Hour')
plt.xlabel('Hour of Day')
plt.ylabel('Day of Week')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/stat_conversion_heatmap.png')
plt.close()

print("All statistical visualizations generated!")
for f in os.listdir(OUTPUT_DIR):
    if f.endswith('.png'):
        print(f"  {f}")

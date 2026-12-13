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

print("Generated: stat_conversion_hour.png")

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

print("Generated: stat_conversion_heatmap.png")

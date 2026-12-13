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

print("Generated: stat_conversion_day.png")

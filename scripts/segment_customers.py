import pandas as pd
import numpy as np
import os
import json
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

SEG_DIR = 'data/segmentation'
VIZ_DIR = 'docs/seg_viz'
os.makedirs(SEG_DIR, exist_ok=True)
os.makedirs(VIZ_DIR, exist_ok=True)

print("=== Customer Segmentation (RFM + KMeans) ===")
df = pd.read_parquet('data/processed/customer_cleaned.parquet')

spend_cols = ['mnt_wines', 'mnt_fruits', 'mnt_meat', 'mnt_fish', 'mnt_sweet', 'mnt_gold']
freq_cols = ['num_deals_purchases', 'num_web_purchases', 'num_catalog_purchases', 'num_store_purchases']

df['rfm_monetary'] = df[spend_cols].sum(axis=1)
df['rfm_frequency'] = df[freq_cols].sum(axis=1)
df['rfm_recency'] = df['recency']
df['total_children'] = df['kidhome'] + df['teenhome']
df['age'] = 2014 - df['year_birth']
df['income'] = df['income'].fillna(df['income'].median())

seg_features = ['rfm_recency', 'rfm_frequency', 'rfm_monetary', 'income', 'total_children', 'age']
X = df[seg_features].values
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Elbow + Silhouette
inertias, silhouettes = [], []
K_range = range(2, 9)
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    silhouettes.append(silhouette_score(X_scaled, labels))
    print(f"K={k}: Inertia={km.inertia_:.0f}, Silhouette={silhouettes[-1]:.4f}")

best_k = list(K_range)[int(np.argmax(silhouettes))]
print(f"\nBest K by silhouette: {best_k}")

final_kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df['cluster'] = final_kmeans.fit_predict(X_scaled)

# Segment profiles
profile = df.groupby('cluster').agg(
    count=('customer_id', 'count'),
    response_rate=('response', 'mean'),
    avg_recency=('rfm_recency', 'mean'),
    avg_frequency=('rfm_frequency', 'mean'),
    avg_monetary=('rfm_monetary', 'mean'),
    avg_income=('income', 'mean'),
    avg_age=('age', 'mean')
).reset_index()
print("\nSegment profiles:")
print(profile.to_string())

# Visualizations
plt.figure(figsize=(10, 5))
plt.subplot(1, 2, 1)
plt.plot(list(K_range), inertias, marker='o')
plt.title('Elbow Method')
plt.xlabel('K')
plt.ylabel('Inertia')
plt.subplot(1, 2, 2)
plt.plot(list(K_range), silhouettes, marker='o', color='teal')
plt.title('Silhouette Score')
plt.xlabel('K')
plt.ylabel('Silhouette')
plt.tight_layout()
plt.savefig(f'{VIZ_DIR}/seg_elbow_silhouette.png')
plt.close()

plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='rfm_monetary', y='rfm_frequency', hue='cluster', palette='Set2')
plt.title('Customer Segments: Monetary vs Frequency')
plt.tight_layout()
plt.savefig(f'{VIZ_DIR}/seg_scatter.png')
plt.close()

# Save results
joblib.dump(scaler, f'{SEG_DIR}/segment_scaler.joblib')
joblib.dump(final_kmeans, f'{SEG_DIR}/kmeans_model.joblib')
df[['customer_id', 'cluster']].to_parquet(f'{SEG_DIR}/customer_clusters.parquet', index=False)

results = {
    'generated_at': datetime.now().isoformat() if False else str(pd.Timestamp.now()),
    'best_k': int(best_k),
    'silhouette_best': float(max(silhouettes)),
    'k_range': list(K_range),
    'inertias': inertias,
    'silhouettes': silhouettes,
    'segment_profiles': profile.to_dict('records'),
    'features_used': seg_features
}
with open(f'{SEG_DIR}/segmentation_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=str)

print("\nSaved: data/segmentation/segmentation_results.json")

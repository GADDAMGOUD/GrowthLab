import os

print("=== Checking Statistical Analysis Output ===\n")

OUTPUT_DIR = 'docs/stat_viz'

if os.path.exists(OUTPUT_DIR):
    files = os.listdir(OUTPUT_DIR)
    print(f"Files in {OUTPUT_DIR}:")
    for f in files:
        path = os.path.join(OUTPUT_DIR, f)
        size = os.path.getsize(path)
        print(f"  {f} ({size:,} bytes)")
else:
    print(f"Directory {OUTPUT_DIR} does not exist")

# Check statistical_summary.json
summary_path = os.path.join(OUTPUT_DIR, 'statistical_summary.json')
if os.path.exists(summary_path):
    import json
    with open(summary_path, 'r') as f:
        summary = json.load(f)
    print("\nStatistical Summary exists!")
    print(f"Keys: {list(summary.keys())}")
    if 'hypothesis_testing' in summary:
        ht = summary['hypothesis_testing']
        print(f"\nAbsolute Lift: {ht.get('absolute_lift', 'N/A')}")
        print(f"Relative Lift: {ht.get('relative_lift', 'N/A')}")
        print(f"Z-test p-value: {ht.get('z_test_pooled', {}).get('p_value', 'N/A')}")
        print(f"Cohen's h: {ht.get('effect_size_cohens_h', 'N/A')}")
        print(f"SRM p-value: {ht.get('srm_check', {}).get('p_value', 'N/A')}")
        print(f"Post-hoc Power: {ht.get('power_analysis', {}).get('post_hoc_power', 'N/A')}")
else:
    print(f"\nNo statistical_summary.json found at {summary_path}")

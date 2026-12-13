import csv
import os
from collections import Counter

def inspect_csv(path):
    print("=" * 60)
    print("INSPECTING FILE:", path)
    print("=" * 60)
    size = os.path.getsize(path)
    print(f"File Size: {size:,} bytes")
    
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        first_line = f.readline()
        second_line = f.readline()
    
    # Delimiter detection
    delim = '\t' if '\t' in first_line else (';' if ';' in first_line else ',')
    print(f"Detected Delimiter: {repr(delim)}")
    print(f"Raw Header Line: {repr(first_line.strip())}")
    
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.reader(f, delimiter=delim)
        header = next(reader)
        print(f"\nHeader Columns ({len(header)}):")
        for idx, col in enumerate(header):
            print(f"  [{idx}] {repr(col)}")
        
        row_count = 0
        num_cols = len(header)
        missing_counts = [0] * num_cols
        sample_rows = []
        unique_rows = set()
        duplicate_count = 0
        col_values = [Counter() for _ in range(num_cols)]
        
        for row in reader:
            row_count += 1
            if len(sample_rows) < 3:
                sample_rows.append(row)
            
            row_tuple = tuple(row)
            if row_tuple in unique_rows:
                duplicate_count += 1
            else:
                unique_rows.add(row_tuple)
                
            for i, val in enumerate(row):
                if val == '' or val.strip().upper() in ('NA', 'NULL', 'NONE', 'NAN'):
                    missing_counts[i] += 1
                if len(col_values[i]) < 100:
                    col_values[i][val.strip()] += 1

        print(f"\nTotal Row Count: {row_count:,}")
        print(f"Duplicate Exact Rows: {duplicate_count:,}")
        print("\nColumn Null/Missing Stats:")
        for col, missing in zip(header, missing_counts):
            pct = (missing / row_count) * 100 if row_count else 0
            print(f"  - {col:30s}: {missing:8,d} missing ({pct:6.2f}%)")
        
        print("\nSample Rows:")
        for idx, s in enumerate(sample_rows):
            print(f"  Row {idx+1}: {s}")
            
        print("\nValue Distributions / Unique Samples:")
        for i, col in enumerate(header):
            top_vals = col_values[i].most_common(5)
            n_unique = len(col_values[i])
            print(f"  Column '{col}' (sample unique counts ~ {n_unique}): {top_vals}")

if __name__ == "__main__":
    inspect_csv('data/raw/marketing_AB.csv')
    print("\n\n")
    inspect_csv('data/raw/marketing_campaign.csv')

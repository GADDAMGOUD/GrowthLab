import csv
from collections import Counter

AB_PATH = 'data/raw/marketing_AB.csv'
CAMP_PATH = 'data/raw/marketing_campaign.csv'

def validate_ab():
    print("=" * 65)
    print("1. MARKETING A/B TESTING DATASET (marketing_AB.csv)")
    print("=" * 65)
    user_ids, dup_users = set(), 0
    group_counts, conversions = Counter(), Counter()
    total_ads_list = []
    
    with open(AB_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            uid = row['user id']
            if uid in user_ids:
                dup_users += 1
            else:
                user_ids.add(uid)
            grp = row['test group']
            group_counts[grp] += 1
            if row['converted'].strip().lower() == 'true':
                conversions[grp] += 1
            try:
                total_ads_list.append(int(row['total ads']))
            except (ValueError, KeyError):
                pass
                
    total_rows = sum(group_counts.values())
    print(f"Total Rows: {total_rows:,}")
    print(f"Unique User IDs: {len(user_ids):,} | Duplicate User IDs: {dup_users}")
    
    print("\nConversion Rates by Group:")
    for grp in sorted(group_counts.keys()):
        n = group_counts[grp]
        conv = conversions[grp]
        rate = conv / n if n > 0 else 0
        pct = (n / total_rows) * 100
        print(f"  * Group '{grp.upper()}': {conv:,} / {n:,} = {rate:.4%} ({rate*100:.3f}%) | {pct:.2f}% share")
    
    ad_rate = conversions['ad'] / group_counts['ad']
    psa_rate = conversions['psa'] / group_counts['psa']
    abs_lift = ad_rate - psa_rate
    rel_lift = (abs_lift / psa_rate) * 100 if psa_rate > 0 else 0
    print(f"\nObserved Lift:")
    print(f"  * Absolute Lift (Ad - PSA): {abs_lift:+.6f} ({abs_lift*100:+.4f}% points)")
    print(f"  * Relative Lift: {rel_lift:+.2f}%")
    
    if total_ads_list:
        total_ads_list.sort()
        n = len(total_ads_list)
        q1, med, q3 = total_ads_list[int(n*0.25)], total_ads_list[int(n*0.5)], total_ads_list[int(n*0.75)]
        iqr = q3 - q1
        upper_fence = q3 + 1.5 * iqr
        outliers = sum(1 for x in total_ads_list if x > upper_fence)
        print(f"\n'total ads' Exposure Summary:")
        print(f"  * Min: {total_ads_list[0]}, Q1: {q1}, Median: {med}, Q3: {q3}, Max: {total_ads_list[-1]}")
        print(f"  * IQR: {iqr}, Upper Fence: {upper_fence}, Outliers: {outliers:,} ({outliers/n*100:.2f}%)")

def validate_campaign():
    print("\n" + "=" * 65)
    print("2. CUSTOMER PERSONALITY DATASET (marketing_campaign.csv)")
    print("=" * 65)
    with open(CAMP_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        fields = reader.fieldnames
        cust_ids, dup_ids = set(), 0
        incomes, birth_years = [], []
        responses = Counter()
        col_distinct = {c: set() for c in fields}
        missing = {c: 0 for c in fields}
        total = 0
        for row in reader:
            total += 1
            cid = row['ID']
            if cid in cust_ids:
                dup_ids += 1
            else:
                cust_ids.add(cid)
            responses[row.get('Response', '')] += 1
            inc = row.get('Income', '').strip()
            if inc:
                try: incomes.append(float(inc))
                except ValueError: missing['Income'] += 1
            else: missing['Income'] += 1
            by = row.get('Year_Birth', '').strip()
            if by:
                try: birth_years.append(int(by))
                except ValueError: pass
            for c in fields:
                val = row[c].strip()
                if not val and c != 'Income': missing[c] += 1
                col_distinct[c].add(val)
                
    print(f"Total Rows: {total:,}")
    print(f"Unique Customer IDs: {len(cust_ids):,} | Duplicate Customer IDs: {dup_ids}")
    print("\nMissing Values:")
    for c, cnt in missing.items():
        if cnt > 0: print(f"  * '{c}': {cnt} ({cnt/total*100:.2f}%)")
    print("\nConstant Columns (Zero Variance):")
    for c, vals in col_distinct.items():
        if len(vals) == 1: print(f"  * '{c}': constant value = {list(vals)[0]}")
    print("\nTarget Distribution ('Response'):")
    for r, cnt in responses.items():
        print(f"  * Response = {r}: {cnt:,} ({cnt/total*100:.2f}%)")
    if incomes:
        incomes.sort()
        n = len(incomes)
        q1, med, q3 = incomes[int(n*0.25)], incomes[int(n*0.5)], incomes[int(n*0.75)]
        iqr = q3 - q1
        upper = q3 + 1.5 * iqr
        outliers = [x for x in incomes if x > upper]
        print(f"\nIncome Summary (N={n}):")
        print(f"  * Min: ${incomes[0]:,.0f}, Q1: ${q1:,.0f}, Median: ${med:,.0f}, Q3: ${q3:,.0f}, Max: ${incomes[-1]:,.0f}")
        print(f"  * Tukey Upper Fence: ${upper:,.0f}, Outliers > Fence: {len(outliers)} ({len(outliers)/n*100:.2f}%)")
        print(f"  * Top 5 Incomes: {[f'${x:,.0f}' for x in incomes[-5:]]}")
    if birth_years:
        birth_years.sort()
        oldest = [y for y in birth_years if y < 1940]
        print(f"\nBirth Year / Age Summary:")
        print(f"  * Min Year: {birth_years[0]}, Max Year: {birth_years[-1]}")
        print(f"  * Unrealistic birth years (< 1940, age > 85+): {oldest}")

if __name__ == '__main__':
    validate_ab()
    validate_campaign()


import pandas as pd
import numpy as np
import scipy.stats as stats
from scipy.stats import norm, chi2_contingency
import statsmodels.stats.api as sms
import statsmodels.stats.proportion as smp
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json
from datetime import datetime

PROC_DIR = 'data/processed'
OUTPUT_DIR = 'docs/stat_viz'
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100

def load_data():
    df = pd.read_parquet(f'{PROC_DIR}/ab_cleaned.parquet')
    if 'Unnamed: 0' in df.columns:
        df = df.drop('Unnamed: 0', axis=1)
    return df

def hypothesis_testing(df):
    print("=== Hypothesis Testing ===\n")
    
    n_ad = len(df[df['test_group'] == 'ad'])
    n_psa = len(df[df['test_group'] == 'psa'])
    c_ad = int(df[df['test_group'] == 'ad']['converted'].sum())
    c_psa = int(df[df['test_group'] == 'psa']['converted'].sum())
    p_ad = c_ad / n_ad
    p_psa = c_psa / n_psa
    p_pool = (c_ad + c_psa) / (n_ad + n_psa)
    
    print(f"H0: p_ad = p_psa (no difference)")
    print(f"H1: p_ad ≠ p_psa (two-sided)")
    print(f"ad: n={n_ad:,}, conv={c_ad:,}, p={p_ad:.6f}")
    print(f"psa: n={n_psa:,}, conv={c_psa:,}, p={p_psa:.6f}")
    
    # Two-Proportion Z-Test (Pooled)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1/n_ad + 1/n_psa))
    z_pool = (p_ad - p_psa) / se_pool
    p_value_pool = 2 * (1 - norm.cdf(abs(z_pool)))
    
    # Two-Proportion Z-Test (Unpooled)
    se_unpool = np.sqrt(p_ad*(1-p_ad)/n_ad + p_psa*(1-p_psa)/n_psa)
    z_unpool = (p_ad - p_psa) / se_unpool
    p_value_unpool = 2 * (1 - norm.cdf(abs(z_unpool)))
    
    # Chi-Square Test
    contingency = np.array([[c_ad, n_ad - c_ad], [c_psa, n_psa - c_psa]])
    chi2, chi2_p, dof, expected = chi2_contingency(contingency, correction=False)
    
    # 95% CIs
    diff = p_ad - p_psa
    se_diff = np.sqrt(p_ad*(1-p_ad)/n_ad + p_psa*(1-p_psa)/n_psa)
    ci_low = diff - 1.96 * se_diff
    ci_high = diff + 1.96 * se_diff
    
    wilson_ad = smp.proportion_confint(c_ad, n_ad, alpha=0.05, method='wilson')
    wilson_psa = smp.proportion_confint(c_psa, n_psa, alpha=0.05, method='wilson')
    
    # Effect Size (Cohen's h)
    h = 2 * (np.arcsin(np.sqrt(p_ad)) - np.arcsin(np.sqrt(p_psa)))
    
    # Relative Lift
    rel_lift = diff / p_psa if p_psa > 0 else np.nan
    var_rel = (se_diff**2 / p_psa**2) + (diff**2 * p_psa*(1-p_psa)/n_psa / p_psa**4)
    se_rel = np.sqrt(var_rel)
    rel_ci_low = rel_lift - 1.96 * se_rel
    rel_ci_high = rel_lift + 1.96 * se_rel
    
    # SRM Check
    expected_ad = (n_ad + n_psa) * 0.96
    expected_psa = (n_ad + n_psa) * 0.04
    srm_chi2 = ((n_ad - expected_ad)**2 / expected_ad) + ((n_psa - expected_psa)**2 / expected_psa)
    srm_p = 1 - stats.chi2.cdf(srm_chi2, df=1)
    
    print(f"\n--- Test Results ---")
    print(f"Z-test (pooled): Z={z_pool:.4f}, p={p_value_pool:.6f}")
    print(f"Z-test (unpooled): Z={z_unpool:.4f}, p={p_value_unpool:.6f}")
    print(f"Chi-square: χ²={chi2:.4f}, p={chi2_p:.6f}")
    print(f"95% CI diff: [{ci_low:.6f}, {ci_high:.6f}]")
    print(f"Relative lift: {rel_lift*100:.2f}% [{rel_ci_low*100:.2f}%, {rel_ci_high*100:.2f}%]")
    print(f"Cohen's h: {h:.4f}")
    print(f"SRM: χ²={srm_chi2:.4f}, p={srm_p:.6f}")
    
    # Power Analysis
    effect_size = smp.proportion_effectsize(p_ad, p_psa)
    power = sms.NormalIndPower().solve_power(
        effect_size=effect_size, nobs1=n_ad, alpha=0.05,
        ratio=n_psa/n_ad, alternative='two-sided'
    )
    mde = sms.NormalIndPower().solve_power(
        effect_size=None, nobs1=n_ad, alpha=0.05, power=0.8,
        ratio=n_psa/n_ad, alternative='two-sided'
    )
    n_required = sms.NormalIndPower().solve_power(
        effect_size=effect_size, nobs1=None, alpha=0.05, power=0.8,
        ratio=n_psa/n_ad, alternative='two-sided'
    )
    print(f"Post-hoc power: {power:.4f}")
    print(f"MDE (Cohen's h): {mde:.4f}")
    print(f"Sample per group for 80% power: {n_required:.0f}")
    
    return {
        'hypotheses': {'H0': 'p_ad = p_psa', 'H1': 'p_ad ≠ p_psa'},
        'group_stats': {
            'ad': {'n': int(n_ad), 'conversions': int(c_ad), 'rate': float(p_ad)},
            'psa': {'n': int(n_psa), 'conversions': int(c_psa), 'rate': float(p_psa)}
        },
        'absolute_lift': float(diff),
        'relative_lift': float(rel_lift),
        'z_test_pooled': {'z': float(z_pool), 'p_value': float(p_value_pool), 'significant': p_value_pool < 0.05},
        'z_test_unpooled': {'z': float(z_unpool), 'p_value': float(p_value_unpool), 'significant': p_value_unpool < 0.05},
        'chi_square': {'chi2': float(chi2), 'p_value': float(chi2_p), 'df': int(dof), 'significant': chi2_p < 0.05},
        'confidence_intervals': {
            'absolute_diff': {'lower': float(ci_low), 'upper': float(ci_high)},
            'relative_lift': {'lower': float(rel_ci_low), 'upper': float(rel_ci_high)},
            'wilson_ad': [float(wilson_ad[0]), float(wilson_ad[1])],
            'wilson_psa': [float(wilson_psa[0]), float(wilson_psa[1])]
        },
        'effect_size_cohens_h': float(h),
        'effect_size_interpretation': 'Small' if abs(h) < 0.2 else 'Medium' if abs(h) < 0.5 else 'Large',
        'srm_check': {
            'expected_allocation': {'ad': 0.96, 'psa': 0.04},
            'observed_allocation': {'ad': float(n_ad/(n_ad+n_psa)), 'psa': float(n_psa/(n_ad+n_psa))},
            'chi2': float(srm_chi2),
            'p_value': float(srm_p),
            'srm_detected': srm_p < 0.05
        },
        'power_analysis': {
            'post_hoc_power': float(power),
            'mde_cohens_h': float(mde),
            'sample_size_per_group_80_power': float(n_required)
        }
    }

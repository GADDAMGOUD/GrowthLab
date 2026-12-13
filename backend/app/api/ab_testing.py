import numpy as np
from typing import Any
"""A/B testing and statistical intelligence endpoints."""
from fastapi import APIRouter, HTTPException

from ..services import artifacts

router = APIRouter(prefix="/ab-testing", tags=["A/B Testing"])


@router.get("/results", summary="A/B test results with statistics")
async def ab_test_results() -> dict[str, Any]:
    """A/B test statistical results (SRM unverified)."""
    try:
        stats = artifacts.load_statistical_summary()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail="Statistical summary not found") from exc

    # Add guardrails
    stats["caveats"] = {
        "srm_status": "unverified",
        "reason": "Original intended allocation is unknown",
        "causality": "Randomization required for causal inference",
        "exposure_note": "total_ads is post-treatment; not a causal driver",
    }

    return {
        "hypotheses": stats.get("hypotheses", {}),
        "group_stats": stats.get("group_stats", {}),
        "lift": {
            "absolute": stats.get("absolute_lift"),
            "relative_percent": round(stats.get("relative_lift", 0) * 100, 2),
        },
        "statistical_tests": {
            "z_test_pooled": stats.get("z_test_pooled"),
            "z_test_unpooled": stats.get("z_test_unpooled"),
            "chi_square": stats.get("chi_square"),
        },
        "confidence_intervals": stats.get("confidence_intervals"),
        "effect_size": {
            "cohens_h": stats.get("effect_size_cohens_h"),
            "interpretation": stats.get("effect_size_interpretation"),
        },
        "power_analysis": stats.get("power_analysis"),
        "srm_check": stats.get("srm_check"),
        "caveats": stats.get("caveats"),
    }


@router.get("/power-calculator", summary="Sample size / power calculator")
async def power_calculator(
    baseline_rate: float = 0.02,
    mde_percent: float = 0.5,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
) -> dict[str, Any]:
    """Calculate required sample size for two-proportion Z-test."""
    import statsmodels.stats.api as sms
    import statsmodels.stats.proportion as smp

    if not (0 < baseline_rate < 1):
        raise ValueError("baseline_rate must be in (0, 1)")
    if not (0 < mde_percent < 100):
        raise ValueError("mde_percent must be in (0, 100)")

    mde_abs = baseline_rate * mde_percent / 100.0
    treatment_rate = baseline_rate + mde_abs
    if treatment_rate >= 1.0:
        treatment_rate = 0.99

    effect_size = smp.proportion_effectsize(baseline_rate, treatment_rate)
    n_per_group = sms.NormalIndPower().solve_power(
        effect_size=effect_size,
        nobs1=None,
        alpha=0.05,
        power=power,
        ratio=ratio,
        alternative="two-sided",
    )

    return {
        "baseline_rate": baseline_rate,
        "mde_absolute": round(mde_abs, 6),
        "mde_relative_percent": mde_percent,
        "effect_size_cohens_h": round(effect_size, 4),
        "sample_size_per_group": int(np.ceil(n_per_group)),
        "total_sample_size": int(np.ceil(n_per_group * (1 + ratio))),
        "inputs": {
            "baseline_rate": baseline_rate,
            "mde_percent": mde_percent,
            "alpha": 0.05,
            "power": power,
            "allocation_ratio": ratio,
        },
    }



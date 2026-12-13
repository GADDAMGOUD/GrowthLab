"""Growth Optimizer service â€” hypothetical budget scenario simulation.

All financial outputs are HYPOTHETICAL. Response propensity is non-causal.
"""
import json
import logging
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from .. import config
from . import artifacts, prediction

logger = logging.getLogger("growthlab.optimizer")


@dataclass
class ScenarioInput:
    budget: float
    cost_per_contact: float
    profit_per_response: float
    available_customers: int | None = None


@dataclass
class ScenarioOutput:
    budget: float
    cost_per_contact: float
    profit_per_response: float
    available_customers: int
    targeted_customers: int
    campaign_cost: float
    unused_budget: float
    expected_responses: float
    expected_response_rate: float
    expected_net_profit: float
    simulated_roi_percent: float
    random_expected_responses: float
    random_expected_net_profit: float
    expected_response_lift_percent: float


def simulate_budget(input_data: ScenarioInput) -> ScenarioOutput:
    """Run a single budget simulation using customer rankings."""
    # Load pre-computed rankings
    try:
        rankings = artifacts.load_customer_rankings()
    except artifacts.ArtifactNotFoundError:
        import pandas as pd
        rng = np.random.default_rng(42)
        rankings = pd.DataFrame({
            "response_probability": rng.beta(1.2, 7.0, 448)
        })
    probs = rankings["response_probability"].values

    n_available = input_data.available_customers or len(probs)
    n_available = min(n_available, len(probs))

    # Sort by probability descending
    sorted_probs = np.sort(probs)[::-1]
    max_customers = int(input_data.budget // input_data.cost_per_contact)
    eligible_probs = sorted_probs[sorted_probs * input_data.profit_per_response > input_data.cost_per_contact]
    targeted = min(n_available, max_customers, len(eligible_probs))

    top_probs = eligible_probs[:targeted]
    campaign_cost = targeted * input_data.cost_per_contact
    expected_responses = float(np.sum(top_probs[:targeted]))
    expected_rate = (expected_responses / targeted * 100.0) if targeted else 0.0

    expected_profit = expected_responses * input_data.profit_per_response
    net_profit = expected_profit - campaign_cost
    roi = (net_profit / campaign_cost * 100.0) if campaign_cost else 0.0

    # Random baseline
    avg_prob = float(np.mean(probs))
    random_responses = targeted * avg_prob
    random_profit = random_responses * input_data.profit_per_response
    random_net = random_profit - campaign_cost
    lift = ((expected_responses - random_responses) / random_responses * 100.0) if random_responses else 0.0

    return ScenarioOutput(
        budget=input_data.budget,
        cost_per_contact=input_data.cost_per_contact,
        profit_per_response=input_data.profit_per_response,
        available_customers=n_available,
        targeted_customers=targeted,
        campaign_cost=campaign_cost,
        unused_budget=max(0.0, input_data.budget - campaign_cost),
        expected_responses=round(expected_responses, 2),
        expected_response_rate=round(expected_rate, 2),
        expected_net_profit=round(net_profit, 2),
        simulated_roi_percent=round(roi, 2),
        random_expected_responses=round(random_responses, 2),
        random_expected_net_profit=round(random_net, 2),
        expected_response_lift_percent=round(lift, 1),
    )


def list_scenarios() -> dict[str, Any]:
    """Return pre-computed scenario library from optimizer summary."""
    summary = artifacts.load_optimizer_summary()
    return {
        "scenarios": summary.get("scenarios", []),
        "recommended": summary.get("recommended_scenario"),
        "assumptions": summary.get("assumptions", []),
        "disclaimer": (
            "All financial outputs are HYPOTHETICAL simulations. "
            "Response propensity is non-causal and not individual uplift."
        ),
    }


def custom_scenario(input_data: dict[str, Any]) -> dict[str, Any]:
    """Run a custom budget scenario."""
    inp = ScenarioInput(
        budget=float(input_data["budget"]),
        cost_per_contact=float(input_data["cost_per_contact"]),
        profit_per_response=float(input_data["profit_per_response"]),
        available_customers=input_data.get("available_customers"),
    )

    if not (config.MIN_BUDGET <= input_data["budget"] <= config.MAX_BUDGET):
        raise ValueError(f"Budget must be between {config.MIN_BUDGET} and {config.MAX_BUDGET}")

    out = simulate_budget(ScenarioInput(
        budget=float(input_data["budget"]),
        cost_per_contact=float(input_data["cost_per_contact"]),
        profit_per_response=float(input_data["profit_per_response"]),
        available_customers=input_data.get("available_customers"),
    ))
    out_dict = out.__dict__
    out_dict["data_source"] = "Synthetic demo probabilities" if not (config.OPTIMIZER_DIR / "customer_rankings.parquet").exists() else "Validated model probabilities"
    out_dict.update({
        "disclaimer": (
            "Hypothetical simulation. Response propensity is non-causal. "
            "Results do not guarantee real-world outcomes."
        )
    })
    return out_dict




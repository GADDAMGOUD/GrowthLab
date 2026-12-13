
import os
import json
import joblib
import numpy as np
import pandas as pd

ML = "data/ml/validated"
OUT = "data/optimizer"

os.makedirs(OUT, exist_ok=True)

print("=== GrowthLab: Growth Optimizer ===")

# Load validated model and evaluation data
model = joblib.load(f"{ML}/final_model.joblib")
data = joblib.load(f"{ML}/validation_split.joblib")

X = data["X_test"].copy()

# Predict campaign response probabilities
probabilities = model.predict_proba(X)[:, 1]

customers = pd.DataFrame({
    "customer_reference": X.index.astype(str),
    "response_probability": probabilities
})

customers = customers.sort_values(
    "response_probability",
    ascending=False
).reset_index(drop=True)

print("Available customers:", len(customers))

# Budget optimization
def simulate_campaign(
    budget,
    cost_per_contact,
    profit_per_response
):
    if budget < 0:
        raise ValueError("Budget cannot be negative.")

    if cost_per_contact <= 0:
        raise ValueError("Contact cost must be positive.")

    if profit_per_response < 0:
        raise ValueError("Profit cannot be negative.")

    capacity = min(
        int(budget / cost_per_contact),
        len(customers)
    )

    # Contact only customers with positive
    # estimated contribution after contact cost
    eligible = customers[
        customers["response_probability"]
        * profit_per_response > cost_per_contact
    ]

    selected = eligible.head(capacity)
    n = len(selected)

    expected_responses = float(
        selected["response_probability"].sum()
    )

    cost = n * cost_per_contact

    expected_profit = (
        expected_responses * profit_per_response - cost
    )

    roi = (
        expected_profit / cost * 100
        if cost > 0 else None
    )

    # Random targeting benchmark at equal spend
    random_responses = float(
        n * customers["response_probability"].mean()
    )

    random_profit = (
        random_responses * profit_per_response - cost
    )

    response_lift = (
        (expected_responses - random_responses)
        / random_responses * 100
        if random_responses > 0 else None
    )

    return {
        "budget": float(budget),
        "cost_per_contact": float(cost_per_contact),
        "profit_per_response": float(profit_per_response),
        "available_customers": len(customers),
        "targeted_customers": n,
        "campaign_cost": float(cost),
        "unused_budget": float(budget - cost),
        "expected_responses": round(expected_responses, 2),
        "expected_response_rate": round(
            expected_responses / n * 100, 2
        ) if n else None,
        "expected_net_profit": round(expected_profit, 2),
        "simulated_roi_percent": round(roi, 2)
        if roi is not None else None,
        "random_expected_responses": round(
            random_responses, 2
        ),
        "random_expected_net_profit": round(
            random_profit, 2
        ),
        "expected_response_lift_percent": round(
            response_lift, 2
        ) if response_lift is not None else None
    }

# Run multiple hypothetical budget scenarios
budgets = [500, 1000, 2000, 3000, 5000]

scenarios = [
    simulate_campaign(
        budget=b,
        cost_per_contact=10,
        profit_per_response=100
    )
    for b in budgets
]

# Select highest expected net profit
best = max(
    scenarios,
    key=lambda s: s["expected_net_profit"]
)

summary = {
    "project": "GrowthLab",
    "module": "Growth Optimizer",
    "model": "Calibrated Logistic Regression",
    "simulation_only": True,
    "currency": "Hypothetical currency units",
    "customer_pool": len(customers),
    "average_response_probability": float(
        probabilities.mean()
    ),
    "strategy": (
        "Rank customers by predicted response probability "
        "and target profitable candidates within budget."
    ),
    "assumptions": [
        "Campaign costs and profits are hypothetical.",
        "Contact cost is constant across customers.",
        "Profit per response excludes contact cost.",
        "Predicted probabilities remain stable.",
        "Response propensity is not causal uplift.",
        "Random benchmark uses the same contact count.",
        "The customer pool is a historical evaluation sample."
    ],
    "scenarios": scenarios,
    "recommended_scenario": best
}

# Save results
customers.to_parquet(
    f"{OUT}/customer_rankings.parquet",
    index=False
)

pd.DataFrame(scenarios).to_csv(
    f"{OUT}/budget_scenarios.csv",
    index=False
)

with open(f"{OUT}/optimizer_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# Display results
print("\n=== Budget Scenario Comparison ===")

print(
    pd.DataFrame(scenarios)[[
        "budget",
        "targeted_customers",
        "expected_responses",
        "expected_net_profit",
        "simulated_roi_percent"
    ]].to_string(index=False)
)

print("\n=== Recommended Scenario ===")
print(json.dumps(best, indent=2))

print("\nGrowth Optimizer completed successfully!")
print("Outputs saved to:", OUT)

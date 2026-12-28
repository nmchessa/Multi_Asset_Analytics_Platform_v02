"""Portfolio stress testing and scenario analysis."""

import numpy as np
import pandas as pd


def calculate_stress_test(
    weights: pd.Series,
    scenario_shocks: pd.Series
) -> dict:
    """
    Calculate portfolio return under a hypothetical stress scenario.
    """

    if not isinstance(weights, pd.Series):
        raise TypeError("weights must be a pandas Series.")

    if not isinstance(scenario_shocks, pd.Series):
        raise TypeError("scenario_shocks must be a pandas Series.")

    if weights.empty:
        raise ValueError("Weights cannot be empty.")

    if set(weights.index) != set(scenario_shocks.index):
        raise ValueError("Weights and scenario shocks must contain identical assets.")

    w = pd.to_numeric(weights, errors="coerce")
    shocks = pd.to_numeric(
        scenario_shocks.reindex(w.index), errors="coerce"
    )

    if w.isna().any() or shocks.isna().any():
        raise ValueError("Weights and shocks must contain valid numeric values.")

    if not np.isfinite(w.to_numpy()).all():
        raise ValueError("Weights must contain only finite values.")

    if not np.isfinite(shocks.to_numpy()).all():
        raise ValueError("Shocks must contain only finite values.")

    if (shocks < -1).any():
        raise ValueError("Asset shocks cannot be below -100%.")

    if not np.isclose(w.sum(), 1.0, atol=1e-8):
        raise ValueError("Portfolio weights must sum to 1.")

    asset_impacts = w * shocks
    portfolio_return = float(asset_impacts.sum())

    return {
        "Portfolio_Stress_Return": portfolio_return,
        "Portfolio_Stress_Loss": -portfolio_return,
        "Asset_Impacts": asset_impacts
    }




def compare_stress_scenarios(
    weights: pd.Series,
    scenarios: dict
) -> pd.DataFrame:
    """
    Run multiple stress scenarios and return a comparison report.
    """

    if not isinstance(scenarios, dict) or not scenarios:
        raise ValueError("scenarios must be a non-empty dictionary.")

    results = []

    for scenario_name, shocks in scenarios.items():

        result = calculate_stress_test(weights, shocks)

        results.append({
            "Scenario": scenario_name,
            "Portfolio_Stress_Return": result["Portfolio_Stress_Return"],
            "Portfolio_Stress_Loss": result["Portfolio_Stress_Loss"]
        })

    report = pd.DataFrame(results)

    report = report.sort_values(
        "Portfolio_Stress_Return"
    ).reset_index(drop=True)

    return report


def calculate_stress_attribution(
    weights: pd.Series,
    scenario_shocks: pd.Series
) -> pd.DataFrame:
    """
    Calculate each asset's contribution to portfolio stress performance.
    """

    result = calculate_stress_test(weights, scenario_shocks)

    w = weights.reindex(scenario_shocks.index)
    shocks = scenario_shocks.reindex(w.index)

    attribution = pd.DataFrame({
        "Portfolio_Weight": w,
        "Asset_Stress_Shock": shocks,
        "Portfolio_Impact": w * shocks
    })

    return attribution

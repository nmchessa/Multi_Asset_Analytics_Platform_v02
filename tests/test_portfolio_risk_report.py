
import numpy as np
import pandas as pd
import pytest

from python.reporting.portfolio_risk_report import (
    generate_integrated_portfolio_risk_dashboard
)


def test_integrated_dashboard_outputs():
    weights = pd.Series({
        "Equity": 0.60,
        "Bonds": 0.40
    })

    asset_returns = pd.DataFrame({
        "Equity": [0.01, -0.02, 0.015, 0.01, -0.005, 0.02, -0.01],
        "Bonds": [0.002, 0.001, -0.001, 0.003, 0.002, 0.001, 0.002]
    })

    portfolio_returns = asset_returns.mul(
        weights, axis=1
    ).sum(axis=1)

    scenarios = {
        "Moderate Correction": pd.Series(
            [-0.15, 0.02],
            index=weights.index
        ),
        "Severe Bear Market": pd.Series(
            [-0.30, -0.05],
            index=weights.index
        )
    }

    bond_portfolio = pd.DataFrame({
        "Bond": ["French Government", "Volkswagen Corporate"],
        "Market_Value": [100000, 250000],
        "Modified_Duration": [3.0, 4.5],
        "Convexity": [12.0, 25.0],
        "Interest_Rate_Shock": [0.01, 0.01],
        "Credit_Spread_Shock": [0.00, 0.015]
    })

    with pytest.warns(UserWarning):
        dashboard = generate_integrated_portfolio_risk_dashboard(
            portfolio_returns,
            asset_returns,
            weights,
            scenarios,
            bond_portfolio
        )

    assert set(dashboard.keys()) == {
        "Portfolio_Overview",
        "Risk_Attribution",
        "Stress_Testing",
        "Fixed_Income",
        "Data_Quality"
    }

    assert dashboard["Data_Quality"]["Return_Observations"] == 7

    assert (
        dashboard["Data_Quality"]["Historical_Risk_Assessment_Reliable"]
        is False
    )


def test_integrated_dashboard_stress_results():
    weights = pd.Series({
        "Equity": 0.60,
        "Bonds": 0.40
    })

    scenarios = {
        "Moderate Correction": pd.Series(
            [-0.15, 0.02],
            index=weights.index
        ),
        "Severe Bear Market": pd.Series(
            [-0.30, -0.05],
            index=weights.index
        )
    }

    from python.investment_analytics.stress_testing import (
        compare_stress_scenarios
    )

    result = compare_stress_scenarios(weights, scenarios)

    moderate = result.loc[
        result["Scenario"] == "Moderate Correction",
        "Portfolio_Stress_Return"
    ].iloc[0]

    severe = result.loc[
        result["Scenario"] == "Severe Bear Market",
        "Portfolio_Stress_Return"
    ].iloc[0]

    assert np.isclose(moderate, -0.082)
    assert np.isclose(severe, -0.20)


def test_integrated_dashboard_rejects_invalid_bond_portfolio():
    weights = pd.Series({
        "Equity": 0.60,
        "Bonds": 0.40
    })

    asset_returns = pd.DataFrame({
        "Equity": [0.01, -0.02, 0.015],
        "Bonds": [0.002, 0.001, -0.001]
    })

    portfolio_returns = asset_returns.mul(
        weights, axis=1
    ).sum(axis=1)

    scenarios = {
        "Moderate Correction": pd.Series(
            [-0.15, 0.02],
            index=weights.index
        )
    }

    invalid_bonds = pd.DataFrame({
        "Bond": ["Invalid Bond"],
        "Market_Value": [-100000],
        "Modified_Duration": [3.0],
        "Convexity": [12.0],
        "Interest_Rate_Shock": [0.01],
        "Credit_Spread_Shock": [0.00]
    })

    with pytest.warns(UserWarning):
        with pytest.raises(ValueError):
            generate_integrated_portfolio_risk_dashboard(
                portfolio_returns,
                asset_returns,
                weights,
                scenarios,
                invalid_bonds
            )

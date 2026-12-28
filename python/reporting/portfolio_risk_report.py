
"""Integrated portfolio risk reporting."""

import pandas as pd

from python.investment_analytics.portfolio import (
    portfolio_risk_metrics
)

from python.investment_analytics.risk_attribution import (
    calculate_covariance_matrix,
    calculate_risk_attribution,
    calculate_diversification_benefit
)


def generate_portfolio_overview(
    portfolio_returns: pd.Series,
    periods_per_year: int = 252,
    confidence: float = 0.95
) -> pd.DataFrame:
    """Generate a structured portfolio performance and risk overview."""

    metrics = portfolio_risk_metrics(
        portfolio_returns,
        periods_per_year=periods_per_year,
        confidence=confidence
    )

    overview = pd.DataFrame({
        "Metric": [
            "Return Observations",
            "Annualised Arithmetic Return",
            "Annualised Volatility",
            "Historical VaR",
            "Historical Expected Shortfall",
            "Maximum Drawdown",
            "ES Tail Observations",
            "Confidence Level"
        ],
        "Value": [
            metrics["Observations"],
            metrics["Annualised_Arithmetic_Return"],
            metrics["Annualised_Volatility"],
            metrics["Historical_VaR_Period"],
            metrics["Historical_Expected_Shortfall_Period"],
            metrics["Maximum_Drawdown"],
            metrics["ES_Tail_Observations"],
            metrics["Confidence_Level"]
        ]
    })

    return overview.set_index("Metric")


def generate_risk_attribution_report(
    asset_returns: pd.DataFrame,
    weights: pd.Series,
    periods_per_year: int = 252
) -> dict:
    """Generate portfolio risk attribution and diversification reporting."""

    covariance_matrix = calculate_covariance_matrix(
        asset_returns,
        periods_per_year=periods_per_year
    )

    attribution = calculate_risk_attribution(
        covariance_matrix,
        weights
    )

    diversification = calculate_diversification_benefit(
        covariance_matrix,
        weights
    )

    return {
        "Risk_Attribution": attribution,
        "Diversification": diversification,
        "Covariance_Matrix": covariance_matrix
    }


from python.investment_analytics.stress_testing import (
    compare_stress_scenarios,
    calculate_stress_attribution
)


def generate_stress_testing_report(
    weights: pd.Series,
    scenarios: dict
) -> dict:
    """
    Generate portfolio stress testing and scenario attribution reports.
    """

    scenario_comparison = compare_stress_scenarios(
        weights,
        scenarios
    )

    scenario_attribution = {}

    for scenario_name, shocks in scenarios.items():

        scenario_attribution[scenario_name] = (
            calculate_stress_attribution(
                weights,
                shocks
            )
        )

    return {
        "Scenario_Comparison": scenario_comparison,
        "Scenario_Attribution": scenario_attribution
    }


from python.investment_analytics.fixed_income import (
    calculate_bond_portfolio_stress,
    bond_dv01,
    weighted_modified_duration
)


def generate_fixed_income_risk_report(
    bond_portfolio: pd.DataFrame
) -> dict:
    """
    Generate bond-level and aggregate fixed-income risk reporting.

    Yield and spread shocks must be expressed as decimals.
    """

    stress_results = calculate_bond_portfolio_stress(
        bond_portfolio
    )

    bond_results = stress_results["Bond_Results"].copy()

    # Calculate DV01 for each bond position.
    bond_results["DV01_EUR"] = [
        bond_dv01(
            market_value=row["Market_Value"],
            modified_duration=row["Modified_Duration"]
        )
        for _, row in bond_portfolio.iterrows()
    ]

    # Calculate portfolio-level weighted modified duration.
    weighted_duration = weighted_modified_duration(
        bond_portfolio["Market_Value"],
        bond_portfolio["Modified_Duration"]
    )

    total_dv01 = bond_results["DV01_EUR"].sum()

    portfolio_summary = stress_results["Portfolio_Summary"].copy()

    portfolio_summary["Weighted_Modified_Duration"] = (
        weighted_duration
    )

    portfolio_summary["Total_DV01_EUR"] = total_dv01

    return {
        "Bond_Risk_Report": bond_results,
        "Portfolio_Summary": portfolio_summary
    }


def generate_integrated_portfolio_risk_dashboard(
    portfolio_returns: pd.Series,
    asset_returns: pd.DataFrame,
    weights: pd.Series,
    scenarios: dict,
    bond_portfolio: pd.DataFrame,
    periods_per_year: int = 252,
    confidence: float = 0.95
) -> dict:
    """
    Generate an integrated portfolio risk dashboard.

    Combines portfolio analytics, risk attribution,
    stress testing and fixed-income risk reporting.
    """

    # 1. Portfolio performance and risk
    overview = generate_portfolio_overview(
        portfolio_returns,
        periods_per_year=periods_per_year,
        confidence=confidence
    )

    # 2. Risk attribution and diversification
    risk_attribution = generate_risk_attribution_report(
        asset_returns,
        weights,
        periods_per_year=periods_per_year
    )

    # 3. Stress testing
    stress_testing = generate_stress_testing_report(
        weights,
        scenarios
    )

    # 4. Fixed-income analytics
    fixed_income = generate_fixed_income_risk_report(
        bond_portfolio
    )

    # 5. Data-quality assessment
    observations = len(portfolio_returns.dropna())

    minimum_observation_threshold = 250
    threshold_met = observations >= minimum_observation_threshold

    data_quality = {
        "Return_Observations": observations,
        "Minimum_Observation_Threshold": minimum_observation_threshold,
        "Minimum_Observation_Threshold_Met": threshold_met,
        "Historical_Risk_Assessment_Reliable": False,
        "Assessment_Warning": (
            "Insufficient historical observations for a robust "
            "historical VaR and Expected Shortfall assessment."
            if not threshold_met
            else
            "Initial observation threshold met. This does not, by itself, "
            "establish statistical reliability or representativeness."
        )
    }

    return {
        "Portfolio_Overview": overview,
        "Risk_Attribution": risk_attribution,
        "Stress_Testing": stress_testing,
        "Fixed_Income": fixed_income,
        "Data_Quality": data_quality
    }

"""First-order fixed-income risk approximations; not a bond pricing engine."""


def bond_price_change_approx(modified_duration: float, convexity: float,
                             yield_change: float) -> float:
    """Approximate percentage price change for a decimal yield change.

    Example: +100bp is yield_change=0.01. Duration is years; convexity is
    conventionally expressed in years squared under the supplied model.
    """
    if modified_duration < 0 or convexity < 0:
        raise ValueError("Duration and convexity must be non-negative.")
    return -modified_duration * yield_change + 0.5 * convexity * yield_change**2


def bond_dv01(market_value: float, modified_duration: float) -> float:
    """Positive EUR sensitivity to a 1bp yield move (absolute magnitude)."""
    if market_value < 0 or modified_duration < 0:
        raise ValueError("Market value and modified duration must be non-negative.")
    return market_value * modified_duration * 0.0001


def weighted_modified_duration(market_values, durations) -> float:
    """Market-value-weighted duration for a homogeneous bond sleeve."""
    values = list(market_values)
    durs = list(durations)
    if len(values) != len(durs) or not values:
        raise ValueError("Market values and durations must be non-empty and equal length.")
    if any(v < 0 for v in values) or any(d < 0 for d in durs) or sum(values) <= 0:
        raise ValueError("Values/durations must be non-negative and market value positive.")
    return sum(v*d for v, d in zip(values, durs)) / sum(values)


def bond_stress_impact(
    market_value: float,
    modified_duration: float,
    convexity: float,
    yield_change: float
) -> dict:
    """
    Estimate bond price and monetary impact under a yield shock.

    Yield change must be expressed as a decimal:
    +100 basis points = 0.01.
    """

    import math

    inputs = [
        market_value,
        modified_duration,
        convexity,
        yield_change
    ]

    if not all(math.isfinite(x) for x in inputs):
        raise ValueError("All inputs must be finite numbers.")

    if market_value < 0:
        raise ValueError("Market value cannot be negative.")

    price_change = bond_price_change_approx(
        modified_duration,
        convexity,
        yield_change
    )

    euro_impact = market_value * price_change
    stressed_market_value = market_value + euro_impact

    return {
        "Initial_Market_Value": market_value,
        "Yield_Shock": yield_change,
        "Estimated_Price_Change": price_change,
        "Estimated_Euro_Impact": euro_impact,
        "Stressed_Market_Value": stressed_market_value
    }


def bond_combined_stress_impact(
    market_value: float,
    modified_duration: float,
    convexity: float,
    interest_rate_change: float,
    credit_spread_change: float
) -> dict:
    """
    Estimate corporate bond impact from combined rate and spread shocks.

    Both yield changes must be expressed as decimals.
    Example: +100 bps = 0.01.
    """

    import math

    inputs = [
        market_value,
        modified_duration,
        convexity,
        interest_rate_change,
        credit_spread_change
    ]

    if not all(math.isfinite(x) for x in inputs):
        raise ValueError("All inputs must be finite numbers.")

    if market_value < 0:
        raise ValueError("Market value cannot be negative.")

    combined_yield_change = (
        interest_rate_change + credit_spread_change
    )

    result = bond_stress_impact(
        market_value,
        modified_duration,
        convexity,
        combined_yield_change
    )

    result["Interest_Rate_Change"] = interest_rate_change
    result["Credit_Spread_Change"] = credit_spread_change
    result["Combined_Yield_Change"] = combined_yield_change

    return result


def calculate_bond_portfolio_stress(
    bond_portfolio
) -> dict:
    """
    Aggregate duration-convexity stress impacts across bond positions.

    Required columns:
    Bond, Market_Value, Modified_Duration, Convexity,
    Interest_Rate_Shock, Credit_Spread_Shock.
    """

    import numpy as np
    import pandas as pd

    required_columns = [
        "Bond",
        "Market_Value",
        "Modified_Duration",
        "Convexity",
        "Interest_Rate_Shock",
        "Credit_Spread_Shock"
    ]

    if not isinstance(bond_portfolio, pd.DataFrame):
        raise TypeError("bond_portfolio must be a pandas DataFrame.")

    if bond_portfolio.empty:
        raise ValueError("Bond portfolio cannot be empty.")

    if not set(required_columns).issubset(bond_portfolio.columns):
        raise ValueError("Bond portfolio is missing required columns.")

    data = bond_portfolio[required_columns].copy()

    if data["Bond"].isna().any():
        raise ValueError("Bond names cannot be missing.")

    numeric_columns = required_columns[1:]

    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    if data[numeric_columns].isna().any().any():
        raise ValueError("Numeric inputs must contain valid numbers.")

    if not np.isfinite(data[numeric_columns].to_numpy()).all():
        raise ValueError("Numeric inputs must be finite.")

    if (data["Market_Value"] < 0).any():
        raise ValueError("Market values cannot be negative.")

    if (data["Modified_Duration"] < 0).any():
        raise ValueError("Modified duration cannot be negative.")

    if (data["Convexity"] < 0).any():
        raise ValueError("Convexity cannot be negative.")

    if (data["Market_Value"].sum() <= 0):
        raise ValueError("Total market value must be positive.")

    results = []

    for _, bond in data.iterrows():

        result = bond_combined_stress_impact(
            market_value=float(bond["Market_Value"]),
            modified_duration=float(bond["Modified_Duration"]),
            convexity=float(bond["Convexity"]),
            interest_rate_change=float(bond["Interest_Rate_Shock"]),
            credit_spread_change=float(bond["Credit_Spread_Shock"])
        )

        results.append({
            "Bond": bond["Bond"],
            "Initial_Market_Value": result["Initial_Market_Value"],
            "Combined_Yield_Shock": result["Combined_Yield_Change"],
            "Estimated_Price_Change": result["Estimated_Price_Change"],
            "Estimated_Euro_Impact": result["Estimated_Euro_Impact"],
            "Stressed_Market_Value": result["Stressed_Market_Value"]
        })

    report = pd.DataFrame(results)

    initial_value = float(report["Initial_Market_Value"].sum())
    stressed_value = float(report["Stressed_Market_Value"].sum())
    total_impact = stressed_value - initial_value

    summary = {
        "Initial_Portfolio_Value": initial_value,
        "Total_Euro_Impact": total_impact,
        "Stressed_Portfolio_Value": stressed_value,
        "Portfolio_Stress_Return": total_impact / initial_value
    }

    return {
        "Bond_Results": report,
        "Portfolio_Summary": summary
    }

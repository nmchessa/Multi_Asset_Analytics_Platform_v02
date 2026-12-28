"""Transparent portfolio performance and risk calculations."""
from __future__ import annotations
import numpy as np
import pandas as pd
from python.core.validation import validate_price_panel, validate_weights


def calculate_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Simple periodic returns. Missing observations are not forward-filled."""
    clean = validate_price_panel(prices)
    return clean.pct_change(fill_method=None)


def performance_metrics(prices: pd.DataFrame, periods_per_year: int = 252) -> pd.DataFrame:
    """Per-instrument CAGR, annualised volatility, arithmetic return and max drawdown."""
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive.")
    clean = validate_price_panel(prices)
    rets = clean.pct_change(fill_method=None)
    rows = []
    for col in clean.columns:
        series = clean[col].dropna()
        r = rets[col].dropna()
        years = (series.index[-1] - series.index[0]).days / 365.25 if len(series) > 1 else 0
        cagr = (series.iloc[-1] / series.iloc[0]) ** (1 / years) - 1 if years > 0 else np.nan
        vol = r.std(ddof=1) * np.sqrt(periods_per_year) if len(r) > 1 else np.nan
        arithmetic = r.mean() * periods_per_year if len(r) else np.nan
        drawdown = (series / series.cummax() - 1).min() if len(series) else np.nan
        rows.append({"Instrument": col, "CAGR": cagr, "Arithmetic_Annual_Return": arithmetic,
                     "Annualised_Volatility": vol, "Maximum_Drawdown": drawdown,
                     "Return_Observations": int(r.count())})
    return pd.DataFrame(rows).set_index("Instrument")


def portfolio_return_series(prices: pd.DataFrame, weights: pd.Series) -> pd.Series:
    """Daily rebalanced weighted return series; weights are held constant each period."""
    clean = validate_price_panel(prices)
    w = validate_weights(weights)
    missing = set(w.index) - set(clean.columns)
    if missing:
        raise KeyError(f"Weights reference instruments absent from prices: {sorted(missing)}")
    if set(clean.columns) - set(w.index):
        raise ValueError("Provide one explicit weight for every price-panel column.")
    returns = clean.pct_change(fill_method=None)
    # Do not silently treat missing asset returns as zero.
    aligned = returns.dropna(how="any")
    if aligned.empty:
        raise ValueError("No common complete return observations are available.")
    return aligned.mul(w, axis=1).sum(axis=1).rename("Portfolio_Return")


def portfolio_risk_metrics(returns: pd.Series, periods_per_year: int = 252,
                           confidence: float = 0.95) -> dict:
    """
    Calculate historical portfolio risk metrics.

    Includes annualised arithmetic return, annualised volatility,
    historical VaR, historical Expected Shortfall and maximum drawdown.

    Historical VaR uses a linearly interpolated empirical quantile.
    Expected Shortfall is the average of observations at or below VaR.
    """

    import warnings

        # 1. Validate input type and parameters
    if not isinstance(returns, pd.Series):
        raise TypeError("Returns must be provided as a pandas Series.")

    if (
        isinstance(periods_per_year, bool)
        or not isinstance(periods_per_year, (int, np.integer))
        or periods_per_year <= 0
    ):
        raise ValueError("periods_per_year must be a positive integer.")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float, np.integer, np.floating))
        or not np.isfinite(confidence)
        or not 0 < confidence < 1
    ):
        raise ValueError("confidence must be a finite number between zero and one.")

    # 2. Clean and validate return observations
    r = pd.to_numeric(returns, errors="coerce").dropna()

    if len(r) < 2:
        raise ValueError("At least two valid return observations are required.")

    if not np.isfinite(r.to_numpy()).all():
        raise ValueError("Returns must contain only finite values.")

    if (r < -1).any():
        raise ValueError("Returns cannot be below -100%.")

    # 3. Warn when the sample is too small for meaningful tail-risk analysis
    if len(r) < 250:
        warnings.warn(
            f"Only {len(r)} return observations available. "
            "Historical VaR and Expected Shortfall may be statistically unreliable. "
            "A minimum of 250 observations is recommended for an initial assessment.",
            UserWarning
        )

    # 4. Calculate historical VaR and Expected Shortfall
    quantile_return = float(
        r.quantile(1 - confidence, interpolation="linear")
    )

    tail = r[r <= quantile_return]

    historical_var = -quantile_return
    historical_es = -float(tail.mean())

    # 5. Calculate annualised return and volatility
    annualised_return = float(r.mean() * periods_per_year)

    annualised_volatility = float(
        r.std(ddof=1) * np.sqrt(periods_per_year)
    )

    # 6. Calculate maximum drawdown, including initial portfolio value
    wealth = (1 + r).cumprod()

    wealth_path = np.concatenate(([1.0], wealth.to_numpy()))
    running_peak = np.maximum.accumulate(wealth_path)

    drawdowns = wealth_path / running_peak - 1
    maximum_drawdown = float(drawdowns.min())

    # 7. Return results
    return {
        "Observations": int(r.count()),
        "Annualised_Arithmetic_Return": annualised_return,
        "Annualised_Volatility": annualised_volatility,
        "Historical_VaR_Period": float(historical_var),
        "Historical_Expected_Shortfall_Period": historical_es,
        "ES_Tail_Observations": int(tail.count()),
        "Maximum_Drawdown": maximum_drawdown,
        "Confidence_Level": confidence,
    }
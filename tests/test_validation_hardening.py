
import numpy as np
import pandas as pd
import pytest

from python.core.validation import validate_price_panel, validate_weights


def valid_prices():
    return pd.DataFrame(
        {"Equity": [100.0, 101.0]},
        index=pd.to_datetime(["2026-01-05", "2026-01-06"])
    )


def test_valid_price_panel_is_accepted():
    result = validate_price_panel(valid_prices())
    assert result.shape == (2, 1)


def test_missing_price_is_rejected():
    prices = valid_prices()
    prices.iloc[1, 0] = np.nan

    with pytest.raises(ValueError, match="missing or non-numeric"):
        validate_price_panel(prices)


def test_non_numeric_price_is_rejected():
    prices = valid_prices().astype(object)
    prices.iloc[1, 0] = "invalid"

    with pytest.raises(ValueError, match="missing or non-numeric"):
        validate_price_panel(prices)

def test_infinite_price_is_rejected():
    prices = valid_prices()
    prices.iloc[1, 0] = np.inf

    with pytest.raises(ValueError, match="infinite"):
        validate_price_panel(prices)


def test_duplicate_weight_labels_are_rejected():
    weights = pd.Series([0.5, 0.5], index=["Equity", "Equity"])

    with pytest.raises(ValueError, match="Duplicate asset labels"):
        validate_weights(weights)


def test_infinite_weights_are_rejected():
    weights = pd.Series([np.inf, -np.inf], index=["Equity", "Bonds"])

    with pytest.raises(ValueError, match="infinite"):
        validate_weights(weights)


def test_invalid_tolerance_is_rejected():
    weights = pd.Series([0.6, 0.4], index=["Equity", "Bonds"])

    with pytest.raises(ValueError, match="Tolerance"):
        validate_weights(weights, tolerance=np.inf)


def test_validation_does_not_modify_original_prices():
    prices = valid_prices()
    original = prices.copy(deep=True)

    validate_price_panel(prices)

    pd.testing.assert_frame_equal(prices, original)


def test_validation_does_not_modify_original_weights():
    weights = pd.Series([0.6, 0.4], index=["Equity", "Bonds"])
    original = weights.copy(deep=True)

    validate_weights(weights)

    pd.testing.assert_series_equal(weights, original)

from python.investment_analytics.portfolio import portfolio_risk_metrics


def test_risk_metrics_rejects_non_series_input():
    with pytest.raises(TypeError, match="pandas Series"):
        portfolio_risk_metrics([0.01, 0.02, -0.01])


def test_risk_metrics_rejects_invalid_periods_per_year():
    returns = pd.Series([0.01, 0.02, -0.01])

    with pytest.raises(ValueError, match="positive integer"):
        portfolio_risk_metrics(returns, periods_per_year=252.5)


def test_risk_metrics_rejects_infinite_periods_per_year():
    returns = pd.Series([0.01, 0.02, -0.01])

    with pytest.raises(ValueError, match="positive integer"):
        portfolio_risk_metrics(returns, periods_per_year=np.inf)


def test_risk_metrics_rejects_infinite_confidence():
    returns = pd.Series([0.01, 0.02, -0.01])

    with pytest.raises(ValueError, match="finite number"):
        portfolio_risk_metrics(returns, confidence=np.inf)


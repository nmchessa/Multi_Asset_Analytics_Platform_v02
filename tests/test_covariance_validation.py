
import numpy as np
import pandas as pd
import pytest

from python.investment_analytics.risk_attribution import (
    calculate_portfolio_volatility,
    calculate_covariance_matrix,
    calculate_correlation_matrix,
)

def test_valid_positive_semidefinite_covariance():
    weights = pd.Series({"Equity": 0.60, "Bonds": 0.40})

    covariance = pd.DataFrame(
        [[0.04, 0.005], [0.005, 0.01]],
        index=weights.index,
        columns=weights.index
    )

    result = calculate_portfolio_volatility(covariance, weights)

    assert np.isclose(result, 0.1356466, atol=1e-6)


def test_symmetric_non_psd_covariance_is_rejected():
    weights = pd.Series({"Equity": 0.60, "Bonds": 0.40})

    covariance = pd.DataFrame(
        [[1.0, 2.0], [2.0, 1.0]],
        index=weights.index,
        columns=weights.index
    )

    with pytest.raises(ValueError, match="positive semidefinite"):
        calculate_portfolio_volatility(covariance, weights)

def test_covariance_rejects_duplicate_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 1, 2],
    )

    with pytest.raises(ValueError, match="unique"):
        calculate_covariance_matrix(returns)


def test_covariance_rejects_unsorted_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 3, 2],
    )

    with pytest.raises(ValueError, match="sorted ascending"):
        calculate_covariance_matrix(returns)


def test_covariance_accepts_unique_sequential_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 2, 3],
    )

    result = calculate_covariance_matrix(returns)

    assert result.shape == (2, 2)
    assert result.index.equals(result.columns)


def test_tiny_negative_eigenvalue_within_tolerance_is_accepted():
    weights = pd.Series({"Equity": 0.60, "Bonds": 0.40})

    covariance = pd.DataFrame(
        [[1.0, 0.0], [0.0, -1e-12]],
        index=weights.index,
        columns=weights.index
    )

    result = calculate_portfolio_volatility(covariance, weights)

    assert np.isclose(result, 0.60, atol=1e-8)

def test_correlation_rejects_duplicate_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 1, 2],
    )

    with pytest.raises(ValueError, match="unique"):
        calculate_correlation_matrix(returns)


def test_correlation_rejects_unsorted_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 3, 2],
    )

    with pytest.raises(ValueError, match="sorted ascending"):
        calculate_correlation_matrix(returns)


def test_correlation_rejects_duplicate_asset_columns():
    returns = pd.DataFrame(
        [[0.01, 0.02], [0.02, 0.03], [0.03, 0.04]],
        columns=["Equity", "Equity"],
    )

    with pytest.raises(ValueError, match="Duplicate asset columns"):
        calculate_correlation_matrix(returns)


def test_correlation_accepts_valid_sequential_observations():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03, 0.015],
            "Bonds": [0.005, 0.004, 0.006, 0.003],
        },
        index=[1, 2, 3, 4],
    )

    result = calculate_correlation_matrix(returns)

    assert result.shape == (2, 2)
    assert result.index.equals(result.columns)
    assert np.allclose(np.diag(result), 1.0)

def test_correlation_rejects_duplicate_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 1, 2],
    )

    with pytest.raises(ValueError, match="unique"):
        calculate_correlation_matrix(returns)


def test_correlation_rejects_unsorted_observation_labels():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03],
            "Bonds": [0.005, 0.004, 0.006],
        },
        index=[1, 3, 2],
    )

    with pytest.raises(ValueError, match="sorted ascending"):
        calculate_correlation_matrix(returns)


def test_correlation_rejects_duplicate_asset_columns():
    returns = pd.DataFrame(
        [[0.01, 0.02], [0.02, 0.03], [0.03, 0.04]],
        columns=["Equity", "Equity"],
    )

    with pytest.raises(ValueError, match="Duplicate asset columns"):
        calculate_correlation_matrix(returns)


def test_correlation_accepts_valid_sequential_observations():
    returns = pd.DataFrame(
        {
            "Equity": [0.01, 0.02, 0.03, 0.015],
            "Bonds": [0.005, 0.004, 0.006, 0.003],
        },
        index=[1, 2, 3, 4],
    )

    result = calculate_correlation_matrix(returns)

    assert result.shape == (2, 2)
    assert result.index.equals(result.columns)
    assert np.allclose(np.diag(result), 1.0)


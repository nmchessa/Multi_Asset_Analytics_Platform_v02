import numpy as np
import pandas as pd
import pytest

from python.investment_analytics.model_reconciliation import (
    reconcile_python_r_results,
)

from python.investment_analytics.risk_attribution import (
    calculate_covariance_matrix,
)


@pytest.fixture
def asset_returns():
    return pd.DataFrame(
        {
            "Equity": [0.01, -0.02, 0.015, 0.005],
            "Bonds": [0.002, 0.004, -0.001, 0.003],
        },
        index=pd.date_range("2026-01-01", periods=4),
    )


@pytest.fixture
def r_results(asset_returns):
    volatility = asset_returns.std(ddof=1) * np.sqrt(252)
    correlation = asset_returns.corr()

    covariance = calculate_covariance_matrix(
        asset_returns,
        periods_per_year=252,
    )

    rows = []

    # Annualised volatility
    for asset in asset_returns.columns:
        rows.append({
            "Metric": "Annualised_Volatility",
            "Asset_1": asset,
            "Asset_2": np.nan,
            "Value": volatility[asset],
        })

    # Correlation and annualised covariance
    for asset_1 in asset_returns.columns:
        for asset_2 in asset_returns.columns:

            rows.append({
                "Metric": "Pearson_Correlation",
                "Asset_1": asset_1,
                "Asset_2": asset_2,
                "Value": correlation.loc[asset_1, asset_2],
            })

            rows.append({
                "Metric": "Annualised_Covariance",
                "Asset_1": asset_1,
                "Asset_2": asset_2,
                "Value": covariance.loc[asset_1, asset_2],
            })

    return pd.DataFrame(rows)


def test_successful_reconciliation(asset_returns, r_results):
    result = reconcile_python_r_results(asset_returns, r_results)

    assert len(result) == 10
    assert (result["Status"] == "PASS").all()

    covariance_rows = result[
        result["Metric"] == "Annualised_Covariance"
    ]

    assert len(covariance_rows) == 4
    assert (covariance_rows["Status"] == "PASS").all()


def test_rejects_missing_r_result(asset_returns, r_results):
    incomplete = r_results.iloc[:-1].copy()

    with pytest.raises(ValueError, match="incomplete"):
        reconcile_python_r_results(asset_returns, incomplete)


def test_rejects_duplicate_r_result(asset_returns, r_results):
    duplicated = pd.concat(
        [r_results, r_results.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Duplicate"):
        reconcile_python_r_results(asset_returns, duplicated)


def test_rejects_unsupported_metric(asset_returns, r_results):
    invalid = r_results.copy()
    invalid.loc[0, "Metric"] = "Unsupported_Metric"

    with pytest.raises(ValueError, match="Unexpected"):
        reconcile_python_r_results(asset_returns, invalid)


def test_rejects_non_finite_r_value(asset_returns, r_results):
    invalid = r_results.copy()
    invalid.loc[0, "Value"] = np.inf

    with pytest.raises(ValueError, match="non-finite"):
        reconcile_python_r_results(asset_returns, invalid)


def test_rejects_missing_r_value(asset_returns, r_results):
    invalid = r_results.copy()
    invalid.loc[0, "Value"] = np.nan

    with pytest.raises(ValueError, match="missing"):
        reconcile_python_r_results(asset_returns, invalid)


def test_rejects_invalid_tolerance(asset_returns, r_results):
    with pytest.raises(ValueError, match="Tolerance"):
        reconcile_python_r_results(
            asset_returns,
            r_results,
            tolerance=0,
        )


def test_rejects_missing_asset_returns(asset_returns, r_results):
    invalid = asset_returns.copy()
    invalid.iloc[0, 0] = np.nan

    with pytest.raises(ValueError, match="missing"):
        reconcile_python_r_results(invalid, r_results)


def test_rejects_missing_r_column(asset_returns, r_results):
    invalid = r_results.drop(columns=["Value"])

    with pytest.raises(ValueError, match="missing required columns"):
        reconcile_python_r_results(asset_returns, invalid)
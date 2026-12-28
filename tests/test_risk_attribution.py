import sys
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from python.investment_analytics.risk_attribution import (
    calculate_covariance_matrix,
    calculate_correlation_matrix,
    calculate_portfolio_volatility,
    calculate_risk_attribution,
    calculate_diversification_benefit,
)


class TestRiskAttribution(unittest.TestCase):

    def setUp(self):
        self.returns = pd.DataFrame({
            "Equity": [0.01, -0.02, 0.015, 0.005, -0.01],
            "Bonds": [0.002, 0.004, -0.001, 0.003, 0.001],
        })

        self.weights = pd.Series({
            "Equity": 0.6,
            "Bonds": 0.4,
        })

        self.covariance = calculate_covariance_matrix(self.returns)

    def test_covariance_matrix_is_symmetric(self):
        self.assertTrue(
            np.allclose(self.covariance, self.covariance.T)
        )

    def test_correlation_diagonal_equals_one(self):
        correlation = calculate_correlation_matrix(self.returns)
        self.assertTrue(
            np.allclose(np.diag(correlation), 1.0)
        )

    def test_portfolio_volatility_is_positive(self):
        volatility = calculate_portfolio_volatility(
            self.covariance, self.weights
        )
        self.assertGreater(volatility, 0)

    def test_component_contributions_reconcile(self):
        attribution = calculate_risk_attribution(
            self.covariance, self.weights
        )

        volatility = calculate_portfolio_volatility(
            self.covariance, self.weights
        )

        self.assertAlmostEqual(
            attribution["Component_Contribution_Risk"].sum(),
            volatility,
            places=10
        )

    def test_percentage_contributions_sum_to_one(self):
        attribution = calculate_risk_attribution(
            self.covariance, self.weights
        )

        self.assertAlmostEqual(
            attribution["Percentage_Contribution_Risk"].sum(),
            1.0,
            places=10
        )

    def test_diversification_benefit_reconciles(self):
        result = calculate_diversification_benefit(
            self.covariance, self.weights
        )

        expected_benefit = (
            result["Weighted_Standalone_Volatility"]
            - result["Portfolio_Volatility"]
        )

        self.assertAlmostEqual(
            result["Diversification_Benefit"],
            expected_benefit,
            places=10
        )

    def test_invalid_weights_are_rejected(self):
        invalid_weights = pd.Series({
            "Equity": 0.5,
            "Bonds": 0.4,
        })

        with self.assertRaises(ValueError):
            calculate_portfolio_volatility(
                self.covariance, invalid_weights
            )

    def test_mismatched_assets_are_rejected(self):
        invalid_weights = pd.Series({
            "Equity": 0.6,
            "Cash": 0.4,
        })

        with self.assertRaises(ValueError):
            calculate_portfolio_volatility(
                self.covariance, invalid_weights
            )


if __name__ == "__main__":
    unittest.main()

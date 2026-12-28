import sys
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from python.investment_analytics.stress_testing import (
    calculate_stress_test,
    compare_stress_scenarios,
    calculate_stress_attribution,
)


class TestStressTesting(unittest.TestCase):

    def setUp(self):
        self.weights = pd.Series({
            "Equity": 0.6,
            "Bonds": 0.4,
        })

        self.moderate_shocks = pd.Series({
            "Equity": -0.15,
            "Bonds": 0.02,
        })

        self.severe_shocks = pd.Series({
            "Equity": -0.30,
            "Bonds": -0.05,
        })

    def test_moderate_stress_return(self):
        result = calculate_stress_test(
            self.weights, self.moderate_shocks
        )
        self.assertAlmostEqual(
            result["Portfolio_Stress_Return"], -0.082
        )

    def test_severe_stress_return(self):
        result = calculate_stress_test(
            self.weights, self.severe_shocks
        )
        self.assertAlmostEqual(
            result["Portfolio_Stress_Return"], -0.20
        )

    def test_asset_impacts_reconcile(self):
        result = calculate_stress_test(
            self.weights, self.severe_shocks
        )
        self.assertAlmostEqual(
            result["Asset_Impacts"].sum(),
            result["Portfolio_Stress_Return"]
        )

    def test_scenario_comparison(self):
        scenarios = {
            "Moderate": self.moderate_shocks,
            "Severe": self.severe_shocks,
        }

        report = compare_stress_scenarios(
            self.weights, scenarios
        )

        self.assertEqual(report.iloc[0]["Scenario"], "Severe")
        self.assertEqual(len(report), 2)

    def test_stress_attribution_reconciles(self):
        attribution = calculate_stress_attribution(
            self.weights, self.severe_shocks
        )

        self.assertAlmostEqual(
            attribution["Portfolio_Impact"].sum(),
            -0.20
        )

    def test_invalid_weights_are_rejected(self):
        invalid_weights = pd.Series({
            "Equity": 0.5,
            "Bonds": 0.4,
        })

        with self.assertRaises(ValueError):
            calculate_stress_test(
                invalid_weights, self.severe_shocks
            )

    def test_mismatched_assets_are_rejected(self):
        invalid_shocks = pd.Series({
            "Equity": -0.30,
            "Cash": -0.05,
        })

        with self.assertRaises(ValueError):
            calculate_stress_test(
                self.weights, invalid_shocks
            )

    def test_shocks_below_minus_100_percent_are_rejected(self):
        invalid_shocks = pd.Series({
            "Equity": -1.10,
            "Bonds": -0.05,
        })

        with self.assertRaises(ValueError):
            calculate_stress_test(
                self.weights, invalid_shocks
            )


if __name__ == "__main__":
    unittest.main()

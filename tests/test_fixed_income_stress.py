import sys
from pathlib import Path
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from python.investment_analytics.fixed_income import (
    bond_stress_impact,
    bond_combined_stress_impact,
    calculate_bond_portfolio_stress,
)


class TestFixedIncomeStress(unittest.TestCase):

    def setUp(self):
        self.bonds = pd.DataFrame({
            "Bond": ["French Government", "Volkswagen Corporate"],
            "Market_Value": [100000, 250000],
            "Modified_Duration": [3.0, 4.5],
            "Convexity": [12.0, 25.0],
            "Interest_Rate_Shock": [0.01, 0.01],
            "Credit_Spread_Shock": [0.0, 0.015],
        })

    def test_bond_stress_price_change(self):
        result = bond_stress_impact(100000, 5.0, 30.0, 0.01)
        self.assertAlmostEqual(
            result["Estimated_Price_Change"], -0.0485
        )

    def test_bond_stress_euro_impact(self):
        result = bond_stress_impact(100000, 5.0, 30.0, 0.01)
        self.assertAlmostEqual(
            result["Estimated_Euro_Impact"], -4850.0
        )

    def test_combined_rate_and_spread_shock(self):
        result = bond_combined_stress_impact(
            250000, 4.5, 25.0, 0.01, 0.015
        )
        self.assertAlmostEqual(
            result["Combined_Yield_Change"], 0.025
        )
        self.assertAlmostEqual(
            result["Estimated_Price_Change"], -0.1046875
        )

    def test_portfolio_initial_value(self):
        result = calculate_bond_portfolio_stress(self.bonds)
        self.assertAlmostEqual(
            result["Portfolio_Summary"]["Initial_Portfolio_Value"],
            350000.0
        )

    def test_portfolio_reconciliation(self):
        result = calculate_bond_portfolio_stress(self.bonds)
        summary = result["Portfolio_Summary"]

        self.assertAlmostEqual(
            summary["Stressed_Portfolio_Value"],
            summary["Initial_Portfolio_Value"]
            + summary["Total_Euro_Impact"]
        )

    def test_bond_impacts_reconcile(self):
        result = calculate_bond_portfolio_stress(self.bonds)

        individual_impact = (
            result["Bond_Results"]["Estimated_Euro_Impact"].sum()
        )

        self.assertAlmostEqual(
            individual_impact,
            result["Portfolio_Summary"]["Total_Euro_Impact"]
        )

    def test_negative_market_value_rejected(self):
        with self.assertRaises(ValueError):
            bond_stress_impact(-100000, 5.0, 30.0, 0.01)

    def test_missing_portfolio_column_rejected(self):
        invalid_bonds = self.bonds.drop(columns=["Convexity"])

        with self.assertRaises(ValueError):
            calculate_bond_portfolio_stress(invalid_bonds)


if __name__ == "__main__":
    unittest.main()

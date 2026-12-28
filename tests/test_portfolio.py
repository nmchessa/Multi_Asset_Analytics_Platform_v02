
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
import warnings
import numpy as np
import pandas as pd

from python.core.validation import validate_weights, validate_price_panel
from python.investment_analytics.portfolio import (
    calculate_returns,
    portfolio_return_series,
    portfolio_risk_metrics,
)
from python.investment_analytics.fixed_income import (
    bond_price_change_approx,
    bond_dv01,
    weighted_modified_duration,
)


class TestValidation(unittest.TestCase):

    def setUp(self):
        self.idx = pd.date_range("2025-01-01", periods=4, freq="B")
        self.prices = pd.DataFrame(
            {"A": [100, 101, 100, 102], "B": [100, 99, 101, 102]},
            index=self.idx
        )

    # Original tests

    def test_price_panel_accepts_valid_data(self):
        self.assertEqual(validate_price_panel(self.prices).shape, (4, 2))

    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(
            validate_weights(pd.Series({"A": .6, "B": .4})).sum(),
            1.0
        )

    def test_weights_reject_wrong_total(self):
        with self.assertRaises(ValueError):
            validate_weights(pd.Series({"A": .6, "B": .3}))

    def test_returns_first_row_missing(self):
        self.assertTrue(calculate_returns(self.prices).iloc[0].isna().all())

    def test_portfolio_returns(self):
        r = portfolio_return_series(
            self.prices,
            pd.Series({"A": .5, "B": .5})
        )
        self.assertEqual(len(r), 3)

    def test_risk_metrics(self):
        r = portfolio_return_series(
            self.prices,
            pd.Series({"A": .5, "B": .5})
        )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            result = portfolio_risk_metrics(r)

        self.assertGreaterEqual(result["Annualised_Volatility"], 0)
        self.assertEqual(result["Confidence_Level"], .95)

    def test_bond_approximations(self):
        self.assertAlmostEqual(
            bond_price_change_approx(2, 5, .01), -.01975
        )
        self.assertAlmostEqual(bond_dv01(1_000_000, 2), 200)
        self.assertAlmostEqual(
            weighted_modified_duration([50, 50], [1, 3]), 2
        )

    # New risk-engine tests

    def test_invalid_confidence_rejected(self):
        with self.assertRaises(ValueError):
            portfolio_risk_metrics(
                pd.Series([.01, -.01, .02]),
                confidence=1.0
            )

    def test_invalid_periods_per_year_rejected(self):
        with self.assertRaises(ValueError):
            portfolio_risk_metrics(
                pd.Series([.01, -.01, .02]),
                periods_per_year=0
            )

    def test_returns_below_minus_100_percent_rejected(self):
        with self.assertRaises(ValueError):
            portfolio_risk_metrics(
                pd.Series([.01, -1.01, .02])
            )

    def test_missing_returns_are_excluded(self):
        r = pd.Series([.01, np.nan, -.01, .02])

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            result = portfolio_risk_metrics(r)

        self.assertEqual(result["Observations"], 3)

    def test_expected_shortfall_tail_count(self):
        r = pd.Series([-.10, .10, .20, .30])

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            result = portfolio_risk_metrics(r, confidence=.95)

        self.assertEqual(result["ES_Tail_Observations"], 1)
        self.assertAlmostEqual(
            result["Historical_Expected_Shortfall_Period"], .10
        )

    def test_initial_value_included_in_drawdown(self):
        r = pd.Series([-.10, .05])

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            result = portfolio_risk_metrics(r)

        self.assertAlmostEqual(result["Maximum_Drawdown"], -.10)

    def test_small_sample_warning(self):
        r = pd.Series([.01, -.01, .02])

        with self.assertWarns(UserWarning):
            portfolio_risk_metrics(r)


if __name__ == "__main__":
    unittest.main()

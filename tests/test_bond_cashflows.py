import sys
from pathlib import Path
import unittest
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from python.investment_analytics.bond_cashflows import (
    calculate_coupon_amount,
    build_cashflow_schedule,
)


class TestBondCashflows(unittest.TestCase):

    def test_annual_coupon_amount(self):
        amount = calculate_coupon_amount(
            nominal_amount=1000.0,
            coupon_rate_pct=2.875,
            frequency=1
        )
        self.assertAlmostEqual(amount, 28.75)

    def test_semiannual_coupon_amount(self):
        amount = calculate_coupon_amount(
            nominal_amount=1000.0,
            coupon_rate_pct=4.0,
            frequency=2
        )
        self.assertAlmostEqual(amount, 20.0)

    def test_coupon_schedule(self):
        schedule = build_cashflow_schedule(
            nominal_amount=1000.0,
            coupon_rate_pct=2.0,
            payment_dates=[
                date(2027, 1, 15),
                date(2028, 1, 15),
                date(2029, 1, 15)
            ],
            maturity_date=date(2029, 1, 15)
        )

        self.assertEqual(len(schedule), 3)
        self.assertEqual(schedule.iloc[0]["Coupon_Amount"], 20.0)
        self.assertEqual(schedule.iloc[1]["Coupon_Amount"], 20.0)
        self.assertEqual(schedule.iloc[2]["Coupon_Amount"], 20.0)

    def test_final_payment_includes_redemption(self):
        schedule = build_cashflow_schedule(
            nominal_amount=1000.0,
            coupon_rate_pct=2.0,
            payment_dates=[
                date(2028, 1, 15),
                date(2029, 1, 15)
            ],
            maturity_date=date(2029, 1, 15)
        )

        self.assertEqual(schedule.iloc[-1]["Redemption_Amount"], 1000.0)
        self.assertEqual(schedule.iloc[-1]["Total_Cashflow"], 1020.0)

    def test_non_maturity_payment_has_no_redemption(self):
        schedule = build_cashflow_schedule(
            nominal_amount=1000.0,
            coupon_rate_pct=2.0,
            payment_dates=[
                date(2028, 1, 15),
                date(2029, 1, 15)
            ],
            maturity_date=date(2029, 1, 15)
        )

        self.assertEqual(schedule.iloc[0]["Redemption_Amount"], 0.0)

    def test_invalid_nominal_rejected(self):
        with self.assertRaises(ValueError):
            calculate_coupon_amount(
                nominal_amount=-1000.0,
                coupon_rate_pct=2.0,
                frequency=1
            )

    def test_invalid_frequency_rejected(self):
        with self.assertRaises(ValueError):
            calculate_coupon_amount(
                nominal_amount=1000.0,
                coupon_rate_pct=2.0,
                frequency=0
            )

    def test_payment_after_maturity_rejected(self):
        with self.assertRaises(ValueError):
            build_cashflow_schedule(
                nominal_amount=1000.0,
                coupon_rate_pct=2.0,
                payment_dates=[
                    date(2028, 1, 15),
                    date(2030, 1, 15)
                ],
                maturity_date=date(2029, 1, 15)
            )


if __name__ == "__main__":
    unittest.main()

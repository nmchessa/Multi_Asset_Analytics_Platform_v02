"""Contractual bond cash-flow calculations.

Version 0.1:
- Regular fixed-rate coupon calculations.
- Explicit contractual payment dates.
- Principal redemption at maturity.

Irregular coupon periods, business-day adjustments and accrued interest
are deliberately outside this initial implementation.
"""

import math
from datetime import date
import pandas as pd


def calculate_coupon_amount(
    nominal_amount: float,
    coupon_rate_pct: float,
    frequency: int
) -> float:
    """Calculate a regular fixed-rate coupon payment."""

    inputs = [nominal_amount, coupon_rate_pct]

    if not all(math.isfinite(x) for x in inputs):
        raise ValueError("Nominal amount and coupon rate must be finite.")

    if nominal_amount <= 0:
        raise ValueError("Nominal amount must be positive.")

    if coupon_rate_pct < 0:
        raise ValueError("Coupon rate cannot be negative.")

    if isinstance(frequency, bool) or not isinstance(frequency, int):
        raise ValueError("Frequency must be a positive integer.")

    if frequency <= 0:
        raise ValueError("Frequency must be a positive integer.")

    return nominal_amount * (coupon_rate_pct / 100) / frequency


def build_cashflow_schedule(
    nominal_amount: float,
    coupon_rate_pct: float,
    payment_dates: list[date],
    maturity_date: date,
    frequency: int = 1
) -> pd.DataFrame:
    """Build a regular fixed-rate bond cash-flow schedule."""

    if not isinstance(maturity_date, date):
        raise ValueError("Maturity date must be a datetime.date.")

    if not isinstance(payment_dates, (list, tuple)) or not payment_dates:
        raise ValueError("Payment dates must be a non-empty list or tuple.")

    if any(not isinstance(d, date) for d in payment_dates):
        raise ValueError("Every payment date must be a datetime.date.")

    if len(set(payment_dates)) != len(payment_dates):
        raise ValueError("Payment dates must not contain duplicates.")

    if payment_dates != sorted(payment_dates):
        raise ValueError("Payment dates must be in ascending order.")

    if any(d > maturity_date for d in payment_dates):
        raise ValueError("Payment date cannot be after maturity.")

    if payment_dates[-1] != maturity_date:
        raise ValueError("Payment dates must include the maturity date.")

    coupon_amount = calculate_coupon_amount(
        nominal_amount=nominal_amount,
        coupon_rate_pct=coupon_rate_pct,
        frequency=frequency
    )

    records = []

    for payment_date in payment_dates:
        redemption = (
            float(nominal_amount)
            if payment_date == maturity_date
            else 0.0
        )

        records.append({
            "Payment_Date": payment_date,
            "Coupon_Amount": coupon_amount,
            "Redemption_Amount": redemption,
            "Total_Cashflow": coupon_amount + redemption
        })

    return pd.DataFrame(records)

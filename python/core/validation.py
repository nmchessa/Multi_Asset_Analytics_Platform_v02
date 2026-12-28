
"""Input validation helpers. Raw inputs are never modified in place."""
from __future__ import annotations

import math
import numpy as np
import pandas as pd


def validate_price_panel(prices: pd.DataFrame) -> pd.DataFrame:
    """Return a validated copy of a complete, positive price panel."""

    if not isinstance(prices, pd.DataFrame) or prices.empty:
        raise ValueError("Price panel must be a non-empty pandas DataFrame.")

    out = prices.copy()

    if not isinstance(out.index, pd.DatetimeIndex):
        raise TypeError("Price panel index must be a pandas DatetimeIndex.")

    if out.index.hasnans:
        raise ValueError("Price panel index contains missing dates.")

    if out.index.has_duplicates:
        raise ValueError("Duplicate observation dates found.")

    if not out.index.is_monotonic_increasing:
        raise ValueError("Observation dates must be sorted ascending.")

    if out.columns.has_duplicates:
        raise ValueError("Duplicate instrument columns found.")

    if out.columns.isna().any():
        raise ValueError("Instrument columns must not contain missing labels.")

    out = out.apply(pd.to_numeric, errors="coerce")

    if out.isna().any(axis=None):
        raise ValueError(
            "Price panel contains missing or non-numeric observations."
        )

    if not np.isfinite(out.to_numpy(dtype=float)).all():
        raise ValueError("Price panel contains infinite values.")

    if (out <= 0).any(axis=None):
        raise ValueError(
            "Prices must be strictly positive; investigate zero/negative values."
        )

    return out


def validate_weights(
    weights: pd.Series,
    tolerance: float = 1e-8
) -> pd.Series:
    """Validate finite, non-negative portfolio weights summing to one."""

    if not isinstance(weights, pd.Series) or weights.empty:
        raise ValueError("Weights must be a non-empty pandas Series.")

    if weights.index.has_duplicates:
        raise ValueError("Duplicate asset labels found in weights.")

    if weights.index.isna().any():
        raise ValueError("Asset labels must not contain missing values.")

    if isinstance(tolerance, bool) or not isinstance(
        tolerance, (int, float, np.integer, np.floating)
    ):
        raise ValueError("Tolerance must be a finite positive number.")

    if not math.isfinite(float(tolerance)) or tolerance <= 0:
        raise ValueError("Tolerance must be a finite positive number.")

    out = pd.to_numeric(weights, errors="coerce")

    if out.isna().any():
        raise ValueError("Weights contain missing or non-numeric values.")

    if not np.isfinite(out.to_numpy(dtype=float)).all():
        raise ValueError("Weights contain infinite values.")

    if (out < 0).any():
        raise ValueError(
            "Negative weights are not permitted in this long-only model."
        )

    total_weight = float(out.sum())

    if abs(total_weight - 1.0) > tolerance:
        raise ValueError(
            f"Weights must sum to 1.0; received {total_weight:.10f}."
        )

    return out

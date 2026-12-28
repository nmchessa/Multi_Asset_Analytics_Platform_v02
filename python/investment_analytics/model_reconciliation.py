"""Independent Python-R model reconciliation."""

import csv
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from python.investment_analytics.risk_attribution import (
    calculate_correlation_matrix,
    calculate_covariance_matrix,
)

def load_return_data(csv_path: str | Path) -> pd.DataFrame:
    """Load and validate a dated asset return panel."""

    with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
        header = next(csv.reader(file))

    if len(header) != len(set(header)):
        raise ValueError("Duplicate column names detected.")

    if any(not name.strip() for name in header):
        raise ValueError("Column names cannot be empty.")

    data = pd.read_csv(csv_path)

    if data.empty:
        raise ValueError("Return dataset cannot be empty.")

    if "date" not in data.columns:
        raise ValueError("Dataset must contain a date column.")

    if data.columns.duplicated().any():
        raise ValueError("Duplicate column names detected.")

    if data["date"].isna().any():
        raise ValueError("Dates cannot contain missing values.")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")

    if data["date"].isna().any():
        raise ValueError("Invalid dates detected.")

    if data["date"].duplicated().any():
        raise ValueError("Duplicate dates detected.")

    if not data["date"].is_monotonic_increasing:
        raise ValueError("Dates must be in chronological order.")

    asset_returns = data.set_index("date")

    if asset_returns.shape[1] < 2:
        raise ValueError("At least two assets are required.")

    if any(not str(col).strip() for col in asset_returns.columns):
        raise ValueError("Asset names cannot be empty.")

    if len(asset_returns) < 2:
        raise ValueError("At least two observations are required.")

    asset_returns = asset_returns.apply(
        pd.to_numeric, errors="coerce"
    )

    if asset_returns.isna().any().any():
        raise ValueError("Missing or non-numeric returns detected.")

    if not np.isfinite(asset_returns.to_numpy(dtype=float)).all():
        raise ValueError("Returns must be finite.")

    if (asset_returns < -1).any().any():
        raise ValueError("Returns cannot be below -100%.")

    return asset_returns


def calculate_python_volatility(
    asset_returns: pd.DataFrame,
    periods_per_year: int = 252,
) -> pd.Series:
    """Calculate annualised sample volatility for each asset."""

    if (
        isinstance(periods_per_year, bool)
        or not isinstance(periods_per_year, int)
        or periods_per_year <= 0
    ):
        raise ValueError("periods_per_year must be a positive integer.")

    return asset_returns.std(ddof=1) * np.sqrt(periods_per_year)


def calculate_python_correlation(
    asset_returns: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate Pearson correlation using the existing analytics engine."""

    return calculate_correlation_matrix(asset_returns)


def run_r_validation(
    csv_path: str | Path,
    output_path: str | Path,
    r_script_path: str | Path,
    rscript_executable: str | Path = (
        r"C:\Program Files\R\R-4.6.2\bin\x64\Rscript.exe"
    ),
) -> pd.DataFrame:
    """Execute the independent R validation script and load its results."""

    csv_path = Path(csv_path).resolve()
    output_path = Path(output_path).resolve()
    r_script_path = Path(r_script_path).resolve()
    rscript_executable = Path(rscript_executable)

    if not csv_path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    if not r_script_path.is_file():
        raise FileNotFoundError(f"R script not found: {r_script_path}")

    if not rscript_executable.is_file():
        raise FileNotFoundError(
            f"Rscript executable not found: {rscript_executable}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists():
        output_path.unlink()

    command = [
        str(rscript_executable),
        str(r_script_path),
        str(csv_path),
        str(output_path),
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"R validation failed:\n{error.stderr}"
        ) from error

    if not output_path.is_file():
        raise RuntimeError("R validation did not produce an output file.")

    results = pd.read_csv(output_path)

    required_columns = {"Metric", "Asset_1", "Asset_2", "Value"}

    if not required_columns.issubset(results.columns):
        raise ValueError("R output does not contain the expected columns.")

    if results.empty or results["Value"].isna().any():
        raise ValueError("R output contains missing or empty results.")

    return results




def reconcile_python_r_results(
    asset_returns: pd.DataFrame,
    r_results: pd.DataFrame,
    tolerance: float = 1e-8,
) -> pd.DataFrame:
    """Compare Python and R volatility, correlation and covariance."""

    if not isinstance(asset_returns, pd.DataFrame):
        raise TypeError("asset_returns must be a pandas DataFrame.")

    if asset_returns.empty or asset_returns.shape[1] < 2:
        raise ValueError("At least two assets and one observation are required.")

    if asset_returns.columns.duplicated().any():
        raise ValueError("Duplicate asset names detected.")

    if asset_returns.isna().any().any():
        raise ValueError("Asset returns cannot contain missing values.")

    if len(asset_returns) < 2:
        raise ValueError("At least two observations are required.")

    if not np.isfinite(asset_returns.to_numpy(dtype=float)).all():
        raise ValueError("Asset returns must be finite.")

    if (
        isinstance(tolerance, bool)
        or not isinstance(tolerance, (int, float, np.integer, np.floating))
        or not np.isfinite(tolerance)
        or tolerance <= 0
    ):
        raise ValueError("Tolerance must be a finite positive number.")

    if not isinstance(r_results, pd.DataFrame):
        raise TypeError("r_results must be a pandas DataFrame.")

    required_columns = {"Metric", "Asset_1", "Asset_2", "Value"}

    if not required_columns.issubset(r_results.columns):
        raise ValueError("R results are missing required columns.")

    if r_results.empty:
        raise ValueError("R results cannot be empty.")

    if r_results[["Metric", "Asset_1", "Value"]].isna().any().any():
        raise ValueError("R results contain missing required values.")

    correlation_rows = r_results["Metric"] == "Pearson_Correlation"
    volatility_rows = r_results["Metric"] == "Annualised_Volatility"
    covariance_rows = r_results["Metric"] == "Annualised_Covariance"

    if r_results.loc[
        correlation_rows | covariance_rows, "Asset_2"
    ].isna().any():
        raise ValueError("Matrix results contain missing Asset_2 values.")

    if r_results.loc[
        volatility_rows, "Asset_2"
    ].notna().any():
        raise ValueError("Volatility results must not contain Asset_2 values.")

    numeric_values = pd.to_numeric(r_results["Value"], errors="coerce")

    if not np.isfinite(numeric_values.to_numpy(dtype=float)).all():
        raise ValueError("R results contain non-numeric or non-finite values.")

    python_volatility = calculate_python_volatility(asset_returns)
    python_correlation = calculate_python_correlation(asset_returns)

    python_covariance = calculate_covariance_matrix(
        asset_returns,
        periods_per_year=252,
    )

    expected_keys = set()

    for asset in asset_returns.columns:
        expected_keys.add(("Annualised_Volatility", asset, None))

    for asset_1 in asset_returns.columns:
        for asset_2 in asset_returns.columns:
            expected_keys.add(("Pearson_Correlation", asset_1, asset_2))
            expected_keys.add(("Annualised_Covariance", asset_1, asset_2))

    observed_keys = []
    normalised_results = []

    for _, row in r_results.iterrows():

        metric = str(row["Metric"])
        asset_1 = str(row["Asset_1"])

        asset_2 = (
            None
            if pd.isna(row["Asset_2"])
            else str(row["Asset_2"])
        )

        key = (metric, asset_1, asset_2)

        if key not in expected_keys:
            raise ValueError(f"Unexpected or unsupported R result: {key}")

        observed_keys.append(key)

        normalised_results.append({
            "Metric": metric,
            "Asset_1": asset_1,
            "Asset_2": asset_2,
            "R_Value": float(row["Value"]),
        })

    if len(observed_keys) != len(set(observed_keys)):
        raise ValueError("Duplicate results detected in R output.")

    missing_keys = expected_keys - set(observed_keys)

    if missing_keys:
        raise ValueError(
            f"R output is incomplete. Missing results: {sorted(missing_keys)}"
        )

    reconciliation_rows = []

    for row in normalised_results:

        metric = row["Metric"]
        asset_1 = row["Asset_1"]
        asset_2 = row["Asset_2"]
        r_value = row["R_Value"]

        if metric == "Annualised_Volatility":
            python_value = float(python_volatility.loc[asset_1])

        elif metric == "Pearson_Correlation":
            python_value = float(
                python_correlation.loc[asset_1, asset_2]
            )

        elif metric == "Annualised_Covariance":
            python_value = float(
                python_covariance.loc[asset_1, asset_2]
            )

        else:
            raise ValueError(f"Unsupported metric: {metric}")

        difference = abs(python_value - r_value)

        reconciliation_rows.append({
            "Metric": metric,
            "Asset_1": asset_1,
            "Asset_2": asset_2,
            "Python_Value": python_value,
            "R_Value": r_value,
            "Absolute_Difference": difference,
            "Status": "PASS" if difference <= tolerance else "FAIL",
        })

    return pd.DataFrame(reconciliation_rows)

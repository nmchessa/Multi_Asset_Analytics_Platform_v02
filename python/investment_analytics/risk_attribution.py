"""Portfolio risk attribution and diversification analytics."""

import numpy as np
import pandas as pd




def calculate_covariance_matrix(
    asset_returns: pd.DataFrame,
    periods_per_year: int = 252
) -> pd.DataFrame:
    """
    Calculate the annualised covariance matrix of asset returns.

    All assets must have complete observations with unique,
    consistently ordered observation labels.
    """

    if not isinstance(asset_returns, pd.DataFrame):
        raise TypeError("asset_returns must be a pandas DataFrame.")

    if asset_returns.empty or asset_returns.shape[1] < 2:
        raise ValueError("At least two assets are required.")

    if (
        isinstance(periods_per_year, bool)
        or not isinstance(periods_per_year, (int, np.integer))
        or periods_per_year <= 0
    ):
        raise ValueError("periods_per_year must be a positive integer.")

    if asset_returns.columns.has_duplicates:
        raise ValueError("Duplicate asset columns found.")

    if asset_returns.columns.isna().any():
        raise ValueError("Asset labels must not contain missing values.")

    if not asset_returns.index.is_unique:
        raise ValueError("Asset return observation labels must be unique.")

    if not asset_returns.index.is_monotonic_increasing:
        raise ValueError("Asset return observations must be sorted ascending.")

    returns = asset_returns.apply(pd.to_numeric, errors="coerce")

    if returns.isna().any().any():
        raise ValueError(
            "Asset returns cannot contain missing or non-numeric values."
        )

    if not np.isfinite(returns.to_numpy(dtype=float)).all():
        raise ValueError("Asset returns must contain only finite values.")

    if len(returns) < 2:
        raise ValueError("At least two observations are required.")

    return returns.cov() * periods_per_year

def calculate_correlation_matrix(
    asset_returns: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate the asset correlation matrix.

    Requires complete observations, unique asset labels and
    unique, consistently ordered observation labels.
    """

    if not isinstance(asset_returns, pd.DataFrame):
        raise TypeError("asset_returns must be a pandas DataFrame.")

    if asset_returns.empty or asset_returns.shape[1] < 2:
        raise ValueError("At least two assets are required.")

    if asset_returns.columns.has_duplicates:
        raise ValueError("Duplicate asset columns found.")

    if asset_returns.columns.isna().any():
        raise ValueError("Asset labels must not contain missing values.")

    if not asset_returns.index.is_unique:
        raise ValueError("Asset return observation labels must be unique.")

    if not asset_returns.index.is_monotonic_increasing:
        raise ValueError("Asset return observations must be sorted ascending.")

    returns = asset_returns.apply(pd.to_numeric, errors="coerce")

    if returns.isna().any().any():
        raise ValueError(
            "Asset returns cannot contain missing or non-numeric values."
        )

    if not np.isfinite(returns.to_numpy(dtype=float)).all():
        raise ValueError("Asset returns must contain only finite values.")

    if len(returns) < 2:
        raise ValueError("At least two observations are required.")

    if (returns.std(ddof=1) == 0).any():
        raise ValueError(
            "Correlation cannot be calculated for an asset with zero volatility."
        )

    return returns.corr()



def calculate_portfolio_volatility(
    covariance_matrix: pd.DataFrame,
    weights: pd.Series
) -> float:
    """
    Calculate annualised portfolio volatility using a validated
    positive-semidefinite covariance matrix.
    """

    if not isinstance(covariance_matrix, pd.DataFrame):
        raise TypeError("covariance_matrix must be a pandas DataFrame.")

    if not isinstance(weights, pd.Series):
        raise TypeError("weights must be a pandas Series.")

    if covariance_matrix.empty or covariance_matrix.shape[0] != covariance_matrix.shape[1]:
        raise ValueError("Covariance matrix must be non-empty and square.")

    if not covariance_matrix.index.is_unique:
        raise ValueError("Covariance matrix asset labels must be unique.")

    if not covariance_matrix.columns.is_unique:
        raise ValueError("Covariance matrix column labels must be unique.")

    if not covariance_matrix.index.equals(covariance_matrix.columns):
        raise ValueError("Covariance matrix row and column labels must match.")

    if not weights.index.is_unique:
        raise ValueError("Weight asset labels must be unique.")

    if set(weights.index) != set(covariance_matrix.index):
        raise ValueError("Weights and covariance matrix must contain the same assets.")

    w = pd.to_numeric(
        weights.reindex(covariance_matrix.index),
        errors="coerce"
    )

    sigma = covariance_matrix.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if w.isna().any() or not np.isfinite(w.to_numpy()).all():
        raise ValueError("Weights must contain only finite numeric values.")

    if not np.isclose(w.sum(), 1.0, atol=1e-8):
        raise ValueError("Portfolio weights must sum to 1.")

    if sigma.isna().any().any() or not np.isfinite(sigma.to_numpy()).all():
        raise ValueError("Covariance matrix must contain only finite numeric values.")

    sigma_array = sigma.to_numpy(dtype=float)

    # Control 1: Symmetry
    if not np.allclose(
        sigma_array,
        sigma_array.T,
        atol=1e-10,
        rtol=1e-10
    ):
        raise ValueError("Covariance matrix must be symmetric.")

    # Control 2: Positive semidefiniteness
    eigenvalues = np.linalg.eigvalsh(sigma_array)

    eigenvalue_scale = max(
        float(np.max(np.abs(eigenvalues))),
        np.finfo(float).eps
    )

    tolerance = 1e-10 * eigenvalue_scale

    if eigenvalues.min() < -tolerance:
        raise ValueError(
            "Covariance matrix must be positive semidefinite."
        )

    # Portfolio variance: w' * Sigma * w
    variance = float(
        w.to_numpy().T @ sigma_array @ w.to_numpy()
    )

    if variance < -tolerance:
        raise ValueError("Portfolio variance cannot be negative.")

    return float(np.sqrt(max(variance, 0.0)))

def calculate_risk_attribution(
    covariance_matrix: pd.DataFrame,
    weights: pd.Series
) -> pd.DataFrame:
    """
    Calculate marginal, component and percentage risk contributions.
    """
    portfolio_volatility = calculate_portfolio_volatility(
        covariance_matrix,
        weights
    )

    w = weights.reindex(covariance_matrix.index).astype(float)
    sigma = covariance_matrix.astype(float)

    if portfolio_volatility == 0:
        raise ValueError("Risk attribution requires positive portfolio volatility.")

    marginal_risk = sigma @ w / portfolio_volatility
    component_risk = w * marginal_risk
    percentage_risk = component_risk / portfolio_volatility

    standalone_volatility = np.sqrt(np.diag(sigma.to_numpy()))

    return pd.DataFrame({
        "Portfolio_Weight": w,
        "Standalone_Volatility": standalone_volatility,
        "Marginal_Contribution_Risk": marginal_risk,
        "Component_Contribution_Risk": component_risk,
        "Percentage_Contribution_Risk": percentage_risk
    })


def calculate_diversification_benefit(
    covariance_matrix: pd.DataFrame,
    weights: pd.Series
) -> dict:
    """
    Calculate the volatility reduction achieved through diversification.
    """
    portfolio_volatility = calculate_portfolio_volatility(
        covariance_matrix,
        weights
    )

    w = weights.reindex(covariance_matrix.index).astype(float)
    sigma = covariance_matrix.astype(float)

    standalone_volatility = np.sqrt(np.diag(sigma.to_numpy()))

    weighted_standalone_volatility = float(
        (w.to_numpy() * standalone_volatility).sum()
    )

    diversification_benefit = (
        weighted_standalone_volatility - portfolio_volatility
    )

    relative_benefit = (
        diversification_benefit / weighted_standalone_volatility
        if weighted_standalone_volatility > 0 else np.nan
    )

    return {
        "Weighted_Standalone_Volatility": weighted_standalone_volatility,
        "Portfolio_Volatility": portfolio_volatility,
        "Diversification_Benefit": diversification_benefit,
        "Relative_Diversification_Benefit": relative_benefit
    }

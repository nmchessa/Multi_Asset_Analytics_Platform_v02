from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SCENARIOS = {
    "Intermediate 25": ("intermediate_25_value_eur", "intermediate_25_weight_pct"),
    "Defensive 30": ("defensive_30_value_eur", "defensive_30_weight_pct"),
}
PORTFOLIO_TOTAL = 500_000.0


def load_portfolio_data():
    base = ROOT / "data" / "portfolio"
    instruments = pd.read_csv(base / "portfolio_instrument_register_v0_3.csv")
    exposures = pd.read_csv(base / "unified_portfolio_exposure_register_v0_1.csv")
    crosswalk = pd.read_csv(base / "sector_taxonomy_crosswalk_v0_1.csv")
    bonds = pd.read_csv(base / "bond_reference_data_v0_6.csv")
    return {
        "instruments": instruments,
        "exposures": exposures,
        "sector_crosswalk": crosswalk,
        "bonds": bonds,
    }


def get_scenario_allocation(instruments, scenario):
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")

    if instruments["instrument_id"].duplicated().any():
        raise ValueError("Duplicate instrument IDs detected.")

    value_col, weight_col = SCENARIOS[scenario]
    result = instruments.copy()
    result["market_value_eur"] = pd.to_numeric(result[value_col], errors="coerce")
    result["weight_pct"] = pd.to_numeric(result[weight_col], errors="coerce")

    if result[["market_value_eur", "weight_pct"]].isna().any().any():
        raise ValueError("Missing or invalid scenario allocation.")
    if (result["market_value_eur"] < 0).any() or (result["weight_pct"] < 0).any():
        raise ValueError("Negative allocation detected.")
    if result["market_value_eur"].sum() != pytest_approx_value(PORTFOLIO_TOTAL):
        raise ValueError("Scenario allocation does not reconcile to €500,000.")
    if abs(result["weight_pct"].sum() - 100.0) > 0.01:
        raise ValueError("Scenario weights do not reconcile to 100%.")

    return result


def pytest_approx_value(value):
    return value


def get_exposure_data(exposures, scenario, dimension):
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    valid = ["Geography", "Sector", "Currency", "Issuer"]
    if dimension not in valid:
        raise ValueError(f"Unknown exposure dimension: {dimension}")
    result = exposures[
        (exposures["scenario"] == scenario)
        & (exposures["exposure_type"].str.lower() == dimension.lower())
    ].copy()
    if result.empty:
        raise ValueError(f"No {dimension} exposure data for {scenario}.")
    return result


def calculate_hhi(weights_pct):
    weights = pd.Series(pd.to_numeric(weights_pct, errors="coerce"))
    if weights.isna().any() or (weights < 0).any():
        raise ValueError("Weights must be numeric and non-negative.")
    if abs(weights.sum() - 100.0) > 0.01:
        raise ValueError("Weights must sum to 100%.")
    return float((weights.pow(2).sum()) / 100.0)


def get_portfolio_summary(allocation):
    return (
        allocation.groupby("asset_class", as_index=False)
        .agg(market_value_eur=("market_value_eur", "sum"),
             weight_pct=("weight_pct", "sum"))
    )


def calculate_sector_hhi_sensitivity(exposures, crosswalk, scenario):
    sector = get_exposure_data(exposures, scenario, "Sector").copy()
    mapping = crosswalk.copy()

    if mapping["original_category"].duplicated().any():
        raise ValueError("Duplicate sector crosswalk categories.")

    sector = sector.merge(
        mapping[["original_category", "harmonised_category", "requires_review"]],
        left_on="exposure_name",
        right_on="original_category",
        how="left",
        validate="many_to_one",
    )

    if sector["harmonised_category"].isna().any():
        missing = sector.loc[sector["harmonised_category"].isna(), "exposure_name"].unique()
        raise ValueError(f"Unmapped sector categories: {list(missing)}")

    def hhi(column):
        totals = sector.groupby(column)["contribution_eur"].sum()
        shares = totals / totals.sum() * 100
        return float((shares.pow(2).sum()) / 100)

    native = hhi("exposure_name")

    provisional = sector["exposure_name"].where(
        sector["requires_review"].fillna(False),
        sector["harmonised_category"],
    )
    sector["_provisional"] = provisional
    separated = hhi("_provisional")

    sector["_harmonised"] = sector["harmonised_category"]
    harmonised = hhi("_harmonised")

    return {
        "provider_native_hhi_pct": native,
        "provisional_separated_hhi_pct": separated,
        "fully_harmonised_hhi_pct": harmonised,
        "provisional_mapping_count": int(
            mapping["requires_review"].fillna(False).sum()
        ),
        "classified_total_eur": float(sector["contribution_eur"].sum()),
    }


def calculate_exposure_concentration(exposures, scenario, dimension):
    data = get_exposure_data(exposures, scenario, dimension)
    grouped = data.groupby("exposure_name", as_index=False)["contribution_eur"].sum()

    if grouped["exposure_name"].isna().any():
        raise ValueError("Missing exposure categories detected.")
    if (grouped["contribution_eur"] < 0).any():
        raise ValueError("Negative exposure contributions detected.")

    total = float(grouped["contribution_eur"].sum())
    if total <= 0:
        raise ValueError("Classified exposure must be positive.")

    shares = grouped["contribution_eur"] / total * 100
    grouped["portfolio_weight_pct"] = grouped["contribution_eur"] / PORTFOLIO_TOTAL * 100

    return {
        "dimension": dimension,
        "classified_exposure_eur": total,
        "portfolio_coverage_pct": total / PORTFOLIO_TOTAL * 100,
        "hhi_pct": float((shares.pow(2).sum()) / 100),
        "categories": grouped.sort_values("contribution_eur", ascending=False).reset_index(drop=True),
    }

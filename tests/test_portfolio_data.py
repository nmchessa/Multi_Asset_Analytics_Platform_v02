import pytest
import pandas as pd

from python.investment_analytics.portfolio_data import (
    load_portfolio_data,
    get_scenario_allocation,
    get_exposure_data,
    calculate_hhi,
    get_portfolio_summary,
    calculate_sector_hhi_sensitivity,
)


def test_portfolio_register_loads():
    data = load_portfolio_data()
    assert len(data["instruments"]) == 12
    assert len(data["bonds"]) == 6


@pytest.mark.parametrize("scenario, expected_equity, expected_bonds", [
    ("Intermediate 25", 356250.0, 118750.0),
    ("Defensive 30", 332500.0, 142500.0),
])
def test_scenario_allocation_reconciles(scenario, expected_equity, expected_bonds):
    data = load_portfolio_data()
    allocation = get_scenario_allocation(data["instruments"], scenario)

    assert allocation["market_value_eur"].sum() == pytest.approx(500000.0)
    assert allocation["weight_pct"].sum() == pytest.approx(100.0)

    summary = get_portfolio_summary(allocation).set_index("asset_class")
    assert summary.loc["Equity", "market_value_eur"] == pytest.approx(expected_equity)
    assert summary.loc["Fixed Income", "market_value_eur"] == pytest.approx(expected_bonds)


def test_exposure_dimensions_are_available():
    data = load_portfolio_data()
    for scenario in ["Intermediate 25", "Defensive 30"]:
        for dimension in ["Geography", "Sector", "Currency", "Issuer"]:
            assert not get_exposure_data(data["exposures"], scenario, dimension).empty


def test_instrument_hhi_intermediate():
    data = load_portfolio_data()
    allocation = get_scenario_allocation(data["instruments"], "Intermediate 25")
    assert calculate_hhi(allocation["weight_pct"]) == pytest.approx(18.51, abs=0.01)


def test_instrument_hhi_defensive():
    data = load_portfolio_data()
    allocation = get_scenario_allocation(data["instruments"], "Defensive 30")
    assert calculate_hhi(allocation["weight_pct"]) == pytest.approx(16.95, abs=0.01)


def test_hhi_rejects_weights_not_summing_to_100():
    with pytest.raises(ValueError):
        calculate_hhi(pd.Series([50.0, 40.0]))


def test_hhi_rejects_negative_weights():
    with pytest.raises(ValueError):
        calculate_hhi(pd.Series([110.0, -10.0]))


def test_unknown_scenario_is_rejected():
    data = load_portfolio_data()
    with pytest.raises(ValueError):
        get_scenario_allocation(data["instruments"], "Unknown")


def test_unknown_exposure_dimension_is_rejected():
    data = load_portfolio_data()
    with pytest.raises(ValueError):
        get_exposure_data(data["exposures"], "Intermediate 25", "Unknown")


def test_duplicate_instrument_ids_are_rejected():
    data = load_portfolio_data()
    duplicated = pd.concat(
        [data["instruments"], data["instruments"].iloc[[0]]],
        ignore_index=True,
    )
    with pytest.raises(ValueError):
        get_scenario_allocation(duplicated, "Intermediate 25")


@pytest.mark.parametrize(
    "scenario, native, separated, harmonised",
    [
        ("Intermediate 25", 9.5951, 10.4444, 13.1084),
        ("Defensive 30", 11.0459, 11.7766, 14.2332),
    ],
)
def test_sector_hhi_sensitivity(scenario, native, separated, harmonised):
    data = load_portfolio_data()
    result = calculate_sector_hhi_sensitivity(
        data["exposures"], data["sector_crosswalk"], scenario
    )
    assert result["provider_native_hhi_pct"] == pytest.approx(native, abs=0.001)
    assert result["provisional_separated_hhi_pct"] == pytest.approx(separated, abs=0.001)
    assert result["fully_harmonised_hhi_pct"] == pytest.approx(harmonised, abs=0.001)
    assert result["provisional_mapping_count"] == 6


def test_sector_hhi_sensitivity_does_not_change_source_register():
    data = load_portfolio_data()
    original = data["exposures"].copy(deep=True)
    calculate_sector_hhi_sensitivity(
        data["exposures"], data["sector_crosswalk"], "Intermediate 25"
    )
    assert data["exposures"].equals(original)


def test_sector_hhi_sensitivity_rejects_unmapped_category():
    data = load_portfolio_data()
    exposures = data["exposures"].copy()
    mask = (
        (exposures["scenario"] == "Intermediate 25")
        & (exposures["exposure_type"] == "Sector")
    )
    exposures.loc[mask, "exposure_name"] += "_UNMAPPED"

    with pytest.raises(ValueError, match="Unmapped sector categories"):
        calculate_sector_hhi_sensitivity(
            exposures, data["sector_crosswalk"], "Intermediate 25"
        )

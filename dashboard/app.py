from __future__ import annotations

import html
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from python.investment_analytics.portfolio_data import (
    SCENARIOS,
    PORTFOLIO_TOTAL,
    load_portfolio_data,
    get_scenario_allocation,
    get_portfolio_summary,
    get_exposure_data,
    calculate_hhi,
    calculate_exposure_concentration,
    calculate_sector_hhi_sensitivity,
)

# ---------------------------------------------------------------------------
# Page configuration and visual system
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Asset Investment Analytics Platform | v0.4",
    page_icon="▥",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#061B2B"
PANEL = "#0B263B"
PANEL2 = "#102F47"
BORDER = "#1D526B"
TEAL = "#20D9BD"
BLUE = "#2699E6"
PALE = "#A9D7F2"
WHITE = "#F2F7FB"
MUTED = "#9BB2C3"
GOLD = "#E8C65A"
RED = "#FF6675"
GREEN = "#39D98A"

st.markdown(
    f"""
    <style>
    #MainMenu, footer {{visibility:hidden;}}
    .stApp, [data-testid="stAppViewContainer"] {{background:{NAVY}; color:{WHITE};}}
    [data-testid="stHeader"] {{background:{NAVY};}}
    [data-testid="stSidebar"] {{background:#041522; border-right:1px solid {BORDER};}}
    [data-testid="stSidebar"] * {{color:{WHITE};}}
    .block-container {{max-width:1700px; padding:0.6rem 1rem 1.4rem 1rem;}}
    .platform-header {{
        display:flex; justify-content:space-between; align-items:center; gap:18px;
        border-bottom:1px solid {BORDER}; padding:7px 0 15px; margin-bottom:13px;
    }}
    .brand-title {{font-size:25px; font-weight:750; letter-spacing:-.4px; color:{WHITE};}}
    .brand-subtitle {{font-size:11px; color:{PALE}; margin-top:5px; letter-spacing:.25px;}}
    .version-chip {{
        border:1px solid {BORDER}; border-radius:6px; padding:8px 12px;
        color:{TEAL}; font-size:11px; line-height:1.5; text-align:right; white-space:nowrap;
    }}
    .section-title {{
        color:{WHITE}; font-size:13px; font-weight:750; padding:8px 0 7px;
        border-bottom:1px solid {BORDER}; margin:8px 0 10px;
    }}
    .panel {{
        background:linear-gradient(145deg,{PANEL2},{PANEL});
        border:1px solid {BORDER}; border-radius:8px; padding:12px 13px;
        min-height:100%; margin-bottom:10px;
    }}
    .panel-title {{font-size:12px; color:{PALE}; font-weight:700; margin-bottom:8px;}}
    .kpi {{
        background:linear-gradient(145deg,{PANEL2},{PANEL});
        border:1px solid {BORDER}; border-radius:8px; padding:10px 11px;
        min-height:92px; margin-bottom:8px;
    }}
    .kpi-label {{font-size:10px; color:{PALE}; letter-spacing:.2px;}}
    .kpi-value {{font-size:23px; font-weight:750; color:{WHITE}; margin-top:7px; white-space:nowrap;}}
    .kpi-note {{font-size:9px; color:{MUTED}; margin-top:4px;}}
    .bar-row {{display:grid; grid-template-columns:minmax(90px,1.05fr) 2fr 65px; gap:9px;
               align-items:center; margin:9px 0; font-size:10px; color:{WHITE};}}
    .bar-track {{height:9px; border-radius:8px; background:#17384C; overflow:hidden;}}
    .bar-fill {{height:100%; border-radius:8px; background:{TEAL};}}
    .bar-value {{text-align:right; color:{PALE}; white-space:nowrap;}}
    .muted-note {{font-size:10px; color:{MUTED}; line-height:1.45;}}
    .status-pill {{display:inline-block; padding:3px 7px; border-radius:4px;
                   font-size:9px; background:#164A3A; color:#8CF0BD;}}
    .status-warn {{background:#66551A; color:#FFE18A;}}
    .status-na {{background:#344B5C; color:#C0D2DF;}}
    div[data-testid="stMetric"] {{
        background:linear-gradient(145deg,{PANEL2},{PANEL});
        border:1px solid {BORDER}; border-radius:8px; padding:10px 12px;
    }}
    div[data-testid="stMetricLabel"] {{color:{PALE};}}
    div[data-testid="stMetricValue"] {{color:{WHITE};}}
    [data-testid="stDataFrame"] {{border:1px solid {BORDER}; border-radius:7px;}}
    .stTabs [aria-selected="true"] {{color:{TEAL};}}
    .stCaption {{color:{MUTED};}}
    </style>
    """,
    unsafe_allow_html=True,
)


def eur(value):
    return f"€{float(value):,.0f}"


def pct(value, digits=2):
    return f"{float(value):.{digits}f}%"


def safe_text(value):
    if pd.isna(value):
        return "—"
    return html.escape(str(value))


def bar_chart_html(items, label_col, value_col, value_suffix="%", color=TEAL):
    """Compact horizontal bars; values are sourced from the supplied dataframe."""
    if items.empty:
        return '<div class="muted-note">No classified observations available.</div>'
    max_value = float(items[value_col].max()) if len(items) else 0.0
    max_value = max(max_value, 1e-12)
    out = []
    for _, row in items.iterrows():
        label = safe_text(row[label_col])
        value = float(row[value_col])
        width = max(0.0, min(100.0, value / max_value * 100.0))
        out.append(
            f'<div class="bar-row"><div>{label}</div>'
            f'<div class="bar-track"><div class="bar-fill" '
            f'style="width:{width:.2f}%;background:{color}"></div></div>'
            f'<div class="bar-value">{value:,.2f}{value_suffix}</div></div>'
        )
    return "".join(out)


def show_table(frame, columns=None, rename=None):
    view = frame.copy()
    if columns is not None:
        view = view[columns]
    if rename:
        view = view.rename(columns=rename)
    st.dataframe(view, hide_index=True, width="stretch")


def page_header(page, scenario):
    st.markdown(
        f"""
        <div class="platform-header">
          <div>
            <div class="brand-title">Multi-Asset Investment Analytics Platform</div>
            <div class="brand-subtitle">
              Portfolio Analytics &nbsp;|&nbsp; Five Risk Areas &nbsp;|&nbsp;
              Fixed Income &amp; Cashflows &nbsp;|&nbsp; Macro &amp; Data Validation
            </div>
          </div>
          <div class="version-chip"><b>v0.4 · Analytical Prototype</b><br>
          Research &amp; Demonstration Use Only</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"### {page} <span style='color:{TEAL};font-size:13px'>/ {scenario}</span>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Load source data and validate selected scenario
# ---------------------------------------------------------------------------
try:
    data = load_portfolio_data()
    instruments = data["instruments"]
    exposures = data["exposures"]
    crosswalk = data["sector_crosswalk"]
    bonds = data["bonds"]
except Exception as exc:
    st.error(f"Could not load portfolio source data: {exc}")
    st.stop()

with st.sidebar:
    st.markdown("## ▥ MULTI-ASSET")
    st.caption("INVESTMENT ANALYTICS PLATFORM")
    page = st.radio(
        "WORKSPACE",
        [
            "Portfolio Overview",
            "Exposure Analytics",
            "Fixed Income",
            "Data Quality",
            "Performance & Risk",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    scenario = st.selectbox("PORTFOLIO SCENARIO", list(SCENARIOS), index=0)
    st.caption("v0.4 · Python · R · VBA")
    st.markdown("---")
    st.caption("Research and demonstration software")

try:
    allocation = get_scenario_allocation(instruments, scenario)
    summary = get_portfolio_summary(allocation)
    instrument_hhi = calculate_hhi(allocation["weight_pct"])
except Exception as exc:
    st.error(f"Scenario validation failed: {exc}")
    st.stop()

equity = allocation[allocation["asset_class"] == "Equity"]
fixed_income = allocation[allocation["asset_class"] == "Fixed Income"]
cash = allocation[allocation["asset_class"] == "Cash"]

equity_value = float(equity["market_value_eur"].sum())
fixed_value = float(fixed_income["market_value_eur"].sum())
cash_value = float(cash["market_value_eur"].sum())
equity_weight = float(equity["weight_pct"].sum())
fixed_weight = float(fixed_income["weight_pct"].sum())
cash_weight = float(cash["weight_pct"].sum())
pending_count = int(
    allocation["validation_status"].fillna("").str.contains("PENDING", case=False).sum()
)

page_header(page, scenario)

st.info('Public v0.4 research preview · Hypothetical target allocations, not actual client holdings. Acquisition-date modelling convention: 15 December 2026. S&P 500 EUR Net Total Return is the sole benchmark.')

# Seven compact headline indicators, all sourced from validated scenario data.
kpis = [
    ("Portfolio Value", eur(PORTFOLIO_TOTAL), "Scenario notional"),
    ("Instruments", str(len(allocation)), "Instrument register"),
    ("Equity", pct(equity_weight), eur(equity_value)),
    ("Fixed Income", pct(fixed_weight), eur(fixed_value)),
    ("Cash", pct(cash_weight), eur(cash_value)),
    ("Instrument HHI", f"{instrument_hhi:.2f}%", "HHI on 0–100 scale"),
    ("Pending Checks", f"{pending_count} / {len(allocation)}", "Validation statuses"),
]
cols = st.columns(7)
for col, (label, value, note) in zip(cols, kpis):
    col.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Portfolio Overview
# ---------------------------------------------------------------------------
if page == "Portfolio Overview":
    left, middle, right = st.columns([1.0, 1.15, 1.15], gap="medium")

    with left:
        st.markdown('<div class="section-title">Asset Allocation</div>', unsafe_allow_html=True)
        allocation_bars = pd.DataFrame(
            [
                {"Asset Class": "Equity", "Weight": equity_weight, "Value": equity_value},
                {"Asset Class": "Fixed Income", "Weight": fixed_weight, "Value": fixed_value},
                {"Asset Class": "Cash", "Weight": cash_weight, "Value": cash_value},
            ]
        )
        st.markdown(
            bar_chart_html(allocation_bars, "Asset Class", "Weight"),
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="muted-note">Total portfolio: <b>{eur(PORTFOLIO_TOTAL)}</b>'
            f'<br>Weights reconcile to 100%.</div>',
            unsafe_allow_html=True,
        )

    with middle:
        st.markdown('<div class="section-title">Allocation by Asset Class</div>', unsafe_allow_html=True)
        display_summary = summary.copy()
        display_summary["Market Value"] = display_summary["market_value_eur"].map(eur)
        display_summary["Weight"] = display_summary["weight_pct"].map(pct)
        show_table(
            display_summary,
            ["asset_class", "Market Value", "Weight"],
            {"asset_class": "Asset Class"},
        )
        st.markdown('<div class="section-title">Scenario Allocation Check</div>', unsafe_allow_html=True)
        st.metric("Reconciled portfolio value", eur(allocation["market_value_eur"].sum()))
        st.metric("Reconciled portfolio weight", pct(allocation["weight_pct"].sum()))

    with right:
        st.markdown('<div class="section-title">Validation Snapshot</div>', unsafe_allow_html=True)
        status_counts = (
            allocation.groupby(["asset_class", "validation_status"], dropna=False)
            .size()
            .reset_index(name="Instruments")
        )
        show_table(status_counts, rename={
            "asset_class": "Asset Class",
            "validation_status": "Validation Status",
        })
        st.markdown(
            '<div class="muted-note">A recorded listing or contractual term does not '
            'mean the entire instrument record has passed all validation checks.</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Instrument Register · Selected Scenario</div>', unsafe_allow_html=True)
    instrument_view = allocation[
        [
            "instrument_id", "instrument_name", "isin", "asset_class",
            "market_value_eur", "weight_pct", "data_status", "validation_status",
        ]
    ].copy()
    instrument_view["market_value_eur"] = instrument_view["market_value_eur"].map(eur)
    instrument_view["weight_pct"] = instrument_view["weight_pct"].map(pct)
    show_table(
        instrument_view,
        rename={
            "instrument_id": "ID",
            "instrument_name": "Instrument",
            "isin": "ISIN",
            "asset_class": "Asset Class",
            "market_value_eur": "Allocation Value",
            "weight_pct": "Portfolio Weight",
            "data_status": "Data Status",
            "validation_status": "Validation Status",
        },
    )

    st.markdown('<div class="section-title">Scenario Comparison</div>', unsafe_allow_html=True)
    scenario_rows = []
    for scenario_name in SCENARIOS:
        scenario_alloc = get_scenario_allocation(instruments, scenario_name)
        scenario_summary = get_portfolio_summary(scenario_alloc).set_index("asset_class")
        scenario_rows.append(
            {
                "Scenario": scenario_name,
                "Equity": pct(scenario_summary.loc["Equity", "weight_pct"]),
                "Fixed Income": pct(scenario_summary.loc["Fixed Income", "weight_pct"]),
                "Cash": pct(scenario_summary.loc["Cash", "weight_pct"]),
                "Instrument HHI": f'{calculate_hhi(scenario_alloc["weight_pct"]):.2f}%',
            }
        )
    show_table(pd.DataFrame(scenario_rows))

# ---------------------------------------------------------------------------
# Exposure Analytics
# ---------------------------------------------------------------------------
elif page == "Exposure Analytics":
    tabs = st.tabs(["Geography", "Sector", "Currency", "Issuer"])
    for tab, dimension in zip(tabs, ["Geography", "Sector", "Currency", "Issuer"]):
        with tab:
            try:
                result = calculate_exposure_concentration(exposures, scenario, dimension)
                categories = result["categories"].copy()
                top = categories.head(12)
                m1, m2, m3 = st.columns(3)
                m1.metric("Classified Exposure", eur(result["classified_exposure_eur"]))
                m2.metric("Portfolio Coverage", pct(result["portfolio_coverage_pct"]))
                m3.metric("HHI · Classified Categories", f'{result["hhi_pct"]:.2f}%')

                chart_col, table_col = st.columns([1.0, 1.1], gap="large")
                with chart_col:
                    st.markdown('<div class="section-title">Largest Exposure Categories</div>', unsafe_allow_html=True)
                    st.markdown(
                        bar_chart_html(top, "exposure_name", "portfolio_weight_pct"),
                        unsafe_allow_html=True,
                    )
                with table_col:
                    st.markdown('<div class="section-title">Exposure Detail</div>', unsafe_allow_html=True)
                    detail = top[["exposure_name", "contribution_eur", "portfolio_weight_pct"]].copy()
                    detail["contribution_eur"] = detail["contribution_eur"].map(eur)
                    detail["portfolio_weight_pct"] = detail["portfolio_weight_pct"].map(pct)
                    show_table(detail, rename={
                        "exposure_name": "Category",
                        "contribution_eur": "Contribution",
                        "portfolio_weight_pct": "Portfolio Weight",
                    })

                if dimension == "Geography":
                    st.info(
                        "The source geography dimension includes a cash bucket and other "
                        "non-country classifications. Its HHI is not a pure country-only HHI."
                    )
                elif dimension == "Currency":
                    st.warning(
                        "Currency classification coverage is partial. Unclassified exposure "
                        "is not assumed to be EUR."
                    )
                elif dimension == "Issuer":
                    st.info(
                        "Issuer concentration covers the bond sleeve only. ETF constituent "
                        "issuer look-through is not included."
                    )
                elif dimension == "Sector":
                    sensitivity = calculate_sector_hhi_sensitivity(exposures, crosswalk, scenario)
                    st.markdown('<div class="section-title">Sector HHI · Classification Sensitivity</div>', unsafe_allow_html=True)
                    sens_cols = st.columns(3)
                    sens_cols[0].metric("Provider-native", f'{sensitivity["provider_native_hhi_pct"]:.2f}%')
                    sens_cols[1].metric("Provisional separated", f'{sensitivity["provisional_separated_hhi_pct"]:.2f}%')
                    sens_cols[2].metric("Fully harmonised", f'{sensitivity["fully_harmonised_hhi_pct"]:.2f}%')
                    st.caption(
                        f'{sensitivity["provisional_mapping_count"]} mappings are flagged for review. '
                        "Harmonised HHI is a classification sensitivity, not a replacement for the source view."
                    )

                with st.expander("Source and classification provenance"):
                    source = get_exposure_data(exposures, scenario, dimension)
                    provenance = (
                        source.groupby(["source_status", "classification_status"], dropna=False)
                        .size()
                        .reset_index(name="Records")
                    )
                    show_table(provenance, rename={
                        "source_status": "Source Status",
                        "classification_status": "Classification Status",
                    })
            except Exception as exc:
                st.error(f"{dimension} analytics could not be displayed: {exc}")

    st.markdown('<div class="section-title">Concentration Summary · All Dimensions</div>', unsafe_allow_html=True)
    concentration_rows = []
    for dimension in ["Geography", "Sector", "Currency", "Issuer"]:
        result = calculate_exposure_concentration(exposures, scenario, dimension)
        concentration_rows.append(
            {
                "Dimension": dimension,
                "Classified Exposure": eur(result["classified_exposure_eur"]),
                "Portfolio Coverage": pct(result["portfolio_coverage_pct"]),
                "HHI": f'{result["hhi_pct"]:.2f}%',
            }
        )
    show_table(pd.DataFrame(concentration_rows))

# ---------------------------------------------------------------------------
# Fixed Income
# ---------------------------------------------------------------------------
elif page == "Fixed Income":
    bond_view = bonds.merge(
        allocation[["instrument_id", "market_value_eur", "weight_pct"]],
        on="instrument_id",
        how="left",
        validate="one_to_one",
    )
    bond_count = len(bond_view)
    terms_verified = int(
        bond_view["reference_data_status"].fillna("")
        .str.contains("CONTRACTUAL_TERMS_VERIFIED", case=False).sum()
    )
    schedule_verified = int(
        bond_view["contractual_schedule_status"].fillna("")
        .str.contains("VERIFIED|CAPTURED|CORROBORATED", case=False, regex=True).sum()
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Bond Instruments", str(bond_count))
    c2.metric("Fixed-Income Allocation", eur(fixed_value), pct(fixed_weight))
    c3.metric("Contractual Terms Recorded", f"{terms_verified} / {bond_count}")

    st.markdown('<div class="section-title">Bond Reference and Allocation Register</div>', unsafe_allow_html=True)
    cols = [
        "instrument_name", "isin", "issuer", "currency", "coupon_rate_pct",
        "maturity_date", "market_value_eur", "weight_pct",
        "reference_data_status", "contractual_schedule_status",
    ]
    view = bond_view[cols].copy()
    view["market_value_eur"] = view["market_value_eur"].map(lambda x: eur(x) if pd.notna(x) else "—")
    view["weight_pct"] = view["weight_pct"].map(lambda x: pct(x) if pd.notna(x) else "—")
    view["coupon_rate_pct"] = view["coupon_rate_pct"].map(lambda x: pct(x) if pd.notna(x) else "—")
    show_table(view, rename={
        "instrument_name": "Bond",
        "isin": "ISIN",
        "issuer": "Issuer",
        "currency": "CCY",
        "coupon_rate_pct": "Coupon",
        "maturity_date": "Maturity",
        "market_value_eur": "Portfolio Allocation",
        "weight_pct": "Portfolio Weight",
        "reference_data_status": "Reference Status",
        "contractual_schedule_status": "Schedule Status",
    })

    st.markdown('<div class="section-title">Maturity Profile · Contractual Dates</div>', unsafe_allow_html=True)
    maturity = pd.to_datetime(bond_view["maturity_date"], errors="coerce")
    maturity_view = bond_view.loc[maturity.notna(), ["instrument_name", "market_value_eur"]].copy()
    maturity_view["Maturity Year"] = maturity.loc[maturity.notna()].dt.year.values
    maturity_view = (
        maturity_view.groupby("Maturity Year", as_index=False)["market_value_eur"].sum()
        .sort_values("Maturity Year")
    )
    if not maturity_view.empty:
        maturity_view["Allocation"] = maturity_view["market_value_eur"].map(eur)
        show_table(maturity_view[["Maturity Year", "Allocation"]])
    else:
        st.caption("No valid maturity dates are available for the selected bond register.")

    st.warning(
        "Nominal positions, clean prices, accrued interest and dirty prices are blank. "
        "Yield-to-maturity, market-price valuation, modified duration, convexity and DV01 "
        "are therefore not calculated."
    )
    st.markdown('<div class="section-title">Fixed-Income Return Methodology</div>', unsafe_allow_html=True)
    st.markdown("- BondByISIN historical observations are treated as clean prices.\n- Accrued interest is added only where it is not already included in the source price.\n- Dirty price = clean price + accrued interest.\n- Coupon cashflows are recognised on payment dates; future coupons are not recognised early.\n- Coupon receipts are reinvested proportionally into the equity sleeve; principal repayments are separate.")
    st.caption(
        f"Contractual schedule statuses marked captured, corroborated or verified: "
        f"{schedule_verified} / {bond_count}. This is not a claim that every schedule "
        "convention has been fully validated."
    )
    with st.expander("Contractual validation notes and evidence"):
        evidence_cols = [
            "instrument_name", "validation_note", "evidence_note",
            "primary_document_url", "reference_url",
        ]
        available = [column for column in evidence_cols if column in bond_view.columns]
        show_table(bond_view[available].fillna("—"), rename={
            "instrument_name": "Bond",
            "validation_note": "Validation Note",
            "evidence_note": "Evidence Note",
            "primary_document_url": "Primary Document",
            "reference_url": "Reference URL",
        })

# ---------------------------------------------------------------------------
# Data Quality
# ---------------------------------------------------------------------------
elif page == "Data Quality":
    st.markdown('<div class="section-title">Instrument Validation Register</div>', unsafe_allow_html=True)
    validation_columns = [
        "instrument_id", "instrument_name", "asset_class",
        "data_status", "validation_status", "validation_note",
    ]
    available = [column for column in validation_columns if column in allocation.columns]
    show_table(allocation[available].fillna("—"), rename={
        "instrument_id": "ID",
        "instrument_name": "Instrument",
        "asset_class": "Asset Class",
        "data_status": "Data Status",
        "validation_status": "Validation Status",
        "validation_note": "Validation Note",
    })

    st.markdown('<div class="section-title">Exposure Source and Classification Status</div>', unsafe_allow_html=True)
    selected_exposures = exposures[exposures["scenario"] == scenario]
    exposure_status = (
        selected_exposures.groupby(
            ["exposure_type", "source_status", "classification_status"],
            dropna=False,
        )
        .size()
        .reset_index(name="Records")
    )
    show_table(exposure_status, rename={
        "exposure_type": "Dimension",
        "source_status": "Source Status",
        "classification_status": "Classification Status",
    })

    st.markdown('<div class="section-title">Analytical Limitations Register</div>', unsafe_allow_html=True)
    limitations = pd.DataFrame(
        [
            ("Portfolio performance", "Unavailable", "Validated total-return history for all portfolio instruments is not integrated."),
            ("Volatility / VaR / Expected Shortfall", "Unavailable", "Requires aligned portfolio return series."),
            ("Correlation / risk contribution", "Unavailable", "Requires validated and aligned return histories."),
            ("Geography", "Qualified", "Source dimension includes non-country classifications."),
            ("Currency", "Partial", "Classified currency coverage is incomplete."),
            ("Issuer", "Partial", "Bond sleeve only; ETF issuer look-through is absent."),
            ("Bond valuation", "Unavailable", "Nominal positions and market prices are not populated."),
            ("Duration / convexity / DV01", "Unavailable", "Requires validated bond positions and market yields/prices."),
        ],
        columns=["Metric", "Status", "Reason"],
    )
    show_table(limitations)

    with st.expander("Source file inventory used by this workspace"):
        source_inventory = pd.DataFrame(
            [
                ("Instrument register", "portfolio_instrument_register_v0_3.csv", len(instruments)),
                ("Unified exposure register", "unified_portfolio_exposure_register_v0_1.csv", len(exposures)),
                ("Sector taxonomy crosswalk", "sector_taxonomy_crosswalk_v0_1.csv", len(crosswalk)),
                ("Bond reference register", "bond_reference_data_v0_6.csv", len(bonds)),
            ],
            columns=["Dataset", "Source File", "Rows"],
        )
        show_table(source_inventory)

# ---------------------------------------------------------------------------
# Performance & Risk
# ---------------------------------------------------------------------------
elif page == "Performance & Risk":
    st.warning(
        "Full-portfolio performance and statistical risk metrics are not available yet. "
        "The integrated dataset does not contain a complete validated return history "
        "for all ETFs, bonds and cash."
    )
    st.markdown('<div class="section-title">Five Principal Risk Areas</div>', unsafe_allow_html=True)
    risk_framework = pd.DataFrame([
        ("Market Risk", "Equity and credit-market movements", "Consolidated volatility, VaR, Expected Shortfall and stress loss require an approved return series."),
        ("Interest Rate Risk", "Yield-curve and rate sensitivity", "Duration, convexity and DV01 require validated bond prices, cashflows and position quantities."),
        ("Credit & Counterparty Risk", "Issuer quality, spread and default exposure", "Issuer reference data is available; calibrated spread/default loss measures are not."),
        ("Liquidity Risk", "Ability to liquidate positions under stress", "Stressed liquidation costs and market-depth measures are not calibrated."),
        ("Concentration & Exposure Risk", "Instrument, issuer, sector, geography and currency", "Exposure analytics are available with explicit coverage and classification qualifications."),
    ], columns=["Risk Area", "Coverage", "Current public-build treatment"])
    show_table(risk_framework)
    st.markdown('<div class="section-title">Benchmark and Return Conventions</div>', unsafe_allow_html=True)
    st.write("S&P 500 EUR Net Total Return is the sole benchmark. MSCI World is not used. The legacy illustrative two-instrument sample is not substituted for consolidated returns.")
    unavailable = pd.DataFrame(
        [
            ("Cumulative return", "Unavailable"),
            ("Annualised return", "Unavailable"),
            ("Annualised volatility", "Unavailable"),
            ("Maximum drawdown", "Unavailable"),
            ("Historical VaR / Expected Shortfall", "Unavailable"),
            ("Correlation matrix", "Unavailable"),
            ("Risk contribution", "Unavailable"),
            ("Portfolio stress loss", "Unavailable"),
            ("Sharpe ratio", "Unavailable"),
        ],
        columns=["Metric", "Status"],
    )
    show_table(unavailable)
    st.markdown('<div class="section-title">Data Required to Activate Portfolio Risk Analytics</div>', unsafe_allow_html=True)
    requirements = pd.DataFrame(
        [
            ("Equity instruments", "Validated total-return histories with confirmed identifiers."),
            ("Fixed income", "Position-level nominal amounts and validated bond pricing / cash-flow inputs."),
            ("Cash", "Explicit cash return assumption and effective dates."),
            ("Portfolio construction", "Aligned valuation dates, weights and rebalancing convention."),
            ("Benchmark", "Approved benchmark composition and validated return series."),
        ],
        columns=["Input", "Requirement"],
    )
    show_table(requirements)
    st.caption(
        "The legacy two-instrument illustrative sample is deliberately not reused as a proxy "
        "for this consolidated portfolio."
    )

st.markdown("---")
st.caption(
    "Research and demonstration software only. Not a production risk system, "
    "investment recommendation engine, or source of investment advice."
)
"""Export illustrative portfolio analytics to the Excel dashboard.

Version 0.2 - Work in Progress.
Python remains the source of all financial calculations; Excel is the
presentation and reporting layer.
"""

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from python.investment_analytics.portfolio import (
    calculate_returns,
    portfolio_return_series,
)
from python.reporting.portfolio_risk_report import (
    generate_integrated_portfolio_risk_dashboard,
)


# ---------------------------------------------------------------------
# 1. Project paths and illustrative portfolio configuration
# ---------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
PRICE_FILE = ROOT / "data" / "sample" / "illustrative_prices.csv"
WORKBOOK_FILE = (
    ROOT
    / "output"
    / "reports"
    / "Multi_Asset_Portfolio_Dashboard_v0_2.xlsm"
)

WEIGHTS = pd.Series(
    {
        "Global_Equity_Illustrative": 0.60,
        "Euro_Govt_Bond_Illustrative": 0.40,
    },
    dtype=float,
)

SCENARIOS = {
    "Moderate Correction": pd.Series(
        {
            "Global_Equity_Illustrative": -0.15,
            "Euro_Govt_Bond_Illustrative": 0.02,
        },
        dtype=float,
    ),
    "Severe Bear Market": pd.Series(
        {
            "Global_Equity_Illustrative": -0.30,
            "Euro_Govt_Bond_Illustrative": -0.05,
        },
        dtype=float,
    ),
}

# This is a separate illustrative fixed-income sleeve, not the 60/40
# portfolio used for portfolio-level market-risk calculations.
BOND_PORTFOLIO = pd.DataFrame(
    [
        {
            "Bond": "French Government Bond",
            "Market_Value": 100000.0,
            "Modified_Duration": 3.0,
            "Convexity": 12.0,
            "Interest_Rate_Shock": 0.01,
            "Credit_Spread_Shock": 0.0,
        },
        {
            "Bond": "Polish Government Bond",
            "Market_Value": 75000.0,
            "Modified_Duration": 5.0,
            "Convexity": 35.0,
            "Interest_Rate_Shock": 0.01,
            "Credit_Spread_Shock": 0.0,
        },
        {
            "Bond": "Volkswagen Corporate Bond",
            "Market_Value": 250000.0,
            "Modified_Duration": 4.5,
            "Convexity": 25.0,
            "Interest_Rate_Shock": 0.01,
            "Credit_Spread_Shock": 0.015,
        },
    ]
)

REQUIRED_SHEETS = {
    "Dashboard",
    "Portfolio_Risk",
    "Stress_Testing",
    "Fixed_Income",
    "Data_Inputs",
}


# ---------------------------------------------------------------------
# 2. Excel presentation helpers
# ---------------------------------------------------------------------


def clear_data_rows(worksheet):
    """Clear worksheet values below the header without removing styles."""
    if worksheet.max_row < 2:
        return

    for row in worksheet.iter_rows(
        min_row=2,
        max_row=worksheet.max_row,
        max_col=worksheet.max_column,
    ):
        for cell in row:
            cell.value = None


def write_table(worksheet, rows):
    """Write a list of row values below the existing header row."""
    clear_data_rows(worksheet)

    for row_number, values in enumerate(rows, start=2):
        for column_number, value in enumerate(values, start=1):
            worksheet.cell(
                row=row_number,
                column=column_number,
                value=value,
            )


def format_worksheet(worksheet):
    """Apply consistent formatting to a report worksheet."""
    header_fill = PatternFill("solid", fgColor="17365D")

    for cell in worksheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    for column in worksheet.columns:
        column_letter = column[0].column_letter
        max_length = max(
            (len(str(cell.value or "")) for cell in column),
            default=0,
        )
        worksheet.column_dimensions[column_letter].width = min(
            max(max_length + 3, 12),
            38,
        )

    worksheet.freeze_panes = "A2"


def require_columns(dataframe, required_columns, label):
    """Raise a clear error if an expected report field is absent."""
    missing = [column for column in required_columns if column not in dataframe.columns]
    if missing:
        raise KeyError(f"{label} is missing required columns: {missing}")


# ---------------------------------------------------------------------
# 3. Build reports and export workbook
# ---------------------------------------------------------------------


def export_dashboard():
    """Calculate the illustrative reports and update the Excel workbook."""
    if not PRICE_FILE.exists():
        raise FileNotFoundError(f"Price dataset not found: {PRICE_FILE}")
    if not WORKBOOK_FILE.exists():
        raise FileNotFoundError(f"Excel workbook not found: {WORKBOOK_FILE}")

    prices = pd.read_csv(
        PRICE_FILE,
        index_col=0,
        parse_dates=True,
    )
    if prices.empty:
        raise ValueError("The illustrative price dataset is empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("The price dataset must have a DatetimeIndex.")
    if prices.index.hasnans:
        raise ValueError("The price dataset contains invalid dates.")
    if prices.index.has_duplicates:
        raise ValueError("The price dataset contains duplicate dates.")
    if not prices.index.is_monotonic_increasing:
        prices = prices.sort_index()

    missing_assets = WEIGHTS.index.difference(prices.columns)
    if len(missing_assets):
        raise KeyError(f"Price dataset is missing weighted assets: {list(missing_assets)}")

    # Calculate asset and portfolio returns in Python.
    asset_returns = calculate_returns(prices)
    portfolio_returns = portfolio_return_series(prices, WEIGHTS)

    # Keep only aligned observations for the integrated report.
    aligned = asset_returns.join(portfolio_returns.rename("Portfolio"), how="inner").dropna()
    if aligned.empty:
        raise ValueError("No aligned asset and portfolio return observations are available.")
    asset_returns = aligned[WEIGHTS.index]
    portfolio_returns = aligned["Portfolio"]
    observation_date = prices.index.max().date()

    report = generate_integrated_portfolio_risk_dashboard(
        portfolio_returns=portfolio_returns,
        asset_returns=asset_returns,
        weights=WEIGHTS,
        scenarios=SCENARIOS,
        bond_portfolio=BOND_PORTFOLIO,
    )

    overview = report["Portfolio_Overview"]
    quality = report["Data_Quality"]
    attribution = report["Risk_Attribution"]["Risk_Attribution"]
    stress_report = report["Stress_Testing"]
    fixed_income_report = report["Fixed_Income"]

    require_columns(
        attribution,
        [
            "Portfolio_Weight",
            "Standalone_Volatility",
            "Marginal_Contribution_Risk",
            "Component_Contribution_Risk",
            "Percentage_Contribution_Risk",
        ],
        "Risk attribution report",
    )
    require_columns(
        fixed_income_report["Bond_Risk_Report"],
        ["Bond", "Estimated_Euro_Impact", "DV01_EUR"],
        "Fixed-income bond risk report",
    )

    workbook = load_workbook(WORKBOOK_FILE, keep_vba=True)
    try:
        missing_sheets = REQUIRED_SHEETS.difference(workbook.sheetnames)
        if missing_sheets:
            raise KeyError(f"Workbook is missing required worksheets: {sorted(missing_sheets)}")

        # -------------------------------------------------------------
        # 3.1 Portfolio-level risk and asset-level attribution
        # -------------------------------------------------------------
        risk_sheet = workbook["Portfolio_Risk"]
        risk_sheet["A1"] = "Metric"
        risk_sheet["B1"] = "Value"
        risk_sheet["C1"] = "Unit"
        risk_sheet["D1"] = "Observations"

        units = {
            "Return Observations": "Count",
            "Annualised Arithmetic Return": "Percentage - not forecast",
            "Annualised Volatility": "Percentage",
            "Historical VaR": "Period return percentage",
            "Historical Expected Shortfall": "Period return percentage",
            "Maximum Drawdown": "Percentage",
            "ES Tail Observations": "Count",
            "Confidence Level": "Percentage",
        }
        display_names = {
            "Annualised Arithmetic Return": (
                "Annualised Arithmetic Return (Illustrative - Not Forecast)"
            )
        }

        risk_rows = []
        for metric, record in overview.iterrows():
            risk_rows.append(
                [
                    display_names.get(metric, metric),
                    float(record["Value"]),
                    units.get(metric, ""),
                    int(quality["Return_Observations"]),
                ]
            )
        write_table(risk_sheet, risk_rows)

        percentage_metrics = {
            "Annualised Arithmetic Return (Illustrative - Not Forecast)",
            "Annualised Volatility",
            "Historical VaR",
            "Historical Expected Shortfall",
            "Maximum Drawdown",
            "Confidence Level",
        }
        for row_number, row_data in enumerate(risk_rows, start=2):
            if row_data[0] in percentage_metrics:
                risk_sheet.cell(row=row_number, column=2).number_format = "0.00%"

        attribution_headers = [
            "Asset",
            "Portfolio Weight",
            "Standalone Volatility",
            "Marginal Risk Contribution",
            "Component Risk Contribution",
            "Risk Contribution",
        ]
        attribution_start_row = len(risk_rows) + 4
        for column_number, header in enumerate(attribution_headers, start=1):
            cell = risk_sheet.cell(
                row=attribution_start_row,
                column=column_number,
                value=header,
            )
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="17365D")
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True,
            )

        asset_display_names = {
            "Global_Equity_Illustrative": "Global Equities",
            "Euro_Govt_Bond_Illustrative": "Euro Government Bonds",
        }
        for row_number, (asset, record) in enumerate(
            attribution.iterrows(),
            start=attribution_start_row + 1,
        ):
            values = [
                asset_display_names.get(str(asset), str(asset)),
                float(record["Portfolio_Weight"]),
                float(record["Standalone_Volatility"]),
                float(record["Marginal_Contribution_Risk"]),
                float(record["Component_Contribution_Risk"]),
                float(record["Percentage_Contribution_Risk"]),
            ]
            for column_number, value in enumerate(values, start=1):
                risk_sheet.cell(row=row_number, column=column_number, value=value)

        total_row = attribution_start_row + len(attribution) + 1
        risk_sheet.cell(row=total_row, column=1, value="Total")
        risk_sheet.cell(
            row=total_row,
            column=2,
            value=float(attribution["Portfolio_Weight"].sum()),
        )
        risk_sheet.cell(
            row=total_row,
            column=5,
            value=float(attribution["Component_Contribution_Risk"].sum()),
        )
        risk_sheet.cell(
            row=total_row,
            column=6,
            value=float(attribution["Percentage_Contribution_Risk"].sum()),
        )
        for row_number in range(attribution_start_row + 1, total_row + 1):
            for column_number in range(2, 7):
                risk_sheet.cell(
                    row=row_number,
                    column=column_number,
                ).number_format = "0.00%"

        # -------------------------------------------------------------
        # 3.2 Stress testing
        # -------------------------------------------------------------
        stress_rows = []
        for scenario_name, scenario_attribution in stress_report[
            "Scenario_Attribution"
        ].items():
            for asset, record in scenario_attribution.iterrows():
                stress_rows.append(
                    [
                        scenario_name,
                        asset_display_names.get(str(asset), str(asset)),
                        float(record["Portfolio_Weight"]),
                        float(record["Asset_Stress_Shock"]),
                        float(record["Portfolio_Impact"]),
                    ]
                )
        write_table(workbook["Stress_Testing"], stress_rows)

        # -------------------------------------------------------------
        # 3.3 Fixed-income risk
        # -------------------------------------------------------------
        bond_results = fixed_income_report["Bond_Risk_Report"].set_index("Bond")
        fixed_income_rows = []
        for _, bond in BOND_PORTFOLIO.iterrows():
            bond_name = bond["Bond"]
            if bond_name not in bond_results.index:
                raise KeyError(f"Fixed-income report has no result for {bond_name!r}.")
            result = bond_results.loc[bond_name]
            fixed_income_rows.append(
                [
                    bond_name,
                    float(bond["Market_Value"]),
                    float(bond["Modified_Duration"]),
                    float(bond["Convexity"]),
                    float(bond["Interest_Rate_Shock"]),
                    float(bond["Credit_Spread_Shock"]),
                    float(result["Estimated_Euro_Impact"]),
                    float(result["DV01_EUR"]),
                ]
            )
        write_table(workbook["Fixed_Income"], fixed_income_rows)

        # -------------------------------------------------------------
        # 3.4 Data inputs, provenance and quality controls
        # -------------------------------------------------------------
        data_rows = [
            ["Dataset", PRICE_FILE.name, "CSV", "Project sample data", observation_date, "Illustrative"],
            ["Return Observations", quality["Return_Observations"], "Count", "Python", observation_date, "Validated"],
            ["Asset Count", len(WEIGHTS), "Count", "Python", observation_date, "Validated"],
            ["Minimum Observation Threshold", quality["Minimum_Observation_Threshold"], "Count", "Python data-quality control", observation_date, "Initial threshold"],
            ["Minimum Observation Threshold Met", quality["Minimum_Observation_Threshold_Met"], "Boolean", "Python data-quality control", observation_date, "Threshold assessment"],
            ["Historical Risk Assessment", quality["Historical_Risk_Assessment_Reliable"], "Boolean", "Python data-quality control", observation_date, "Reliability not established"],
            ["Risk Assessment Warning", quality["Assessment_Warning"], "Text", "Python", observation_date, "Review required"],
            ["Portfolio Weighting", "60% equity / 40% government bonds", "Allocation", "Illustrative configuration", observation_date, "Illustrative"],
            ["Fixed-Income Portfolio", "Separate EUR 425,000 illustrative bond sleeve", "Portfolio", "Python configuration", observation_date, "Illustrative"],
        ]
        write_table(workbook["Data_Inputs"], data_rows)

        # -------------------------------------------------------------
        # 3.5 Dashboard summary
        # -------------------------------------------------------------
        dashboard = workbook["Dashboard"]
        dashboard["A1"] = "MULTI-ASSET PORTFOLIO ANALYTICS DASHBOARD"
        dashboard["A2"] = "Version 0.2 - Work in Progress"
        dashboard["A3"] = "Illustrative data - Not investment advice"

        stress_comparison = stress_report["Scenario_Comparison"]
        require_columns(
            stress_comparison,
            ["Scenario", "Portfolio_Stress_Return"],
            "Stress scenario comparison",
        )
        moderate = stress_comparison.loc[
            stress_comparison["Scenario"] == "Moderate Correction",
            "Portfolio_Stress_Return",
        ].iloc[0]
        severe = stress_comparison.loc[
            stress_comparison["Scenario"] == "Severe Bear Market",
            "Portfolio_Stress_Return",
        ].iloc[0]
        fixed_summary = fixed_income_report["Portfolio_Summary"]

        dashboard_rows = [
            ["Portfolio risk assessment", ""],
            ["Annualised volatility", float(overview.loc["Annualised Volatility", "Value"])],
            ["Historical VaR", float(overview.loc["Historical VaR", "Value"])],
            ["Historical Expected Shortfall", float(overview.loc["Historical Expected Shortfall", "Value"])],
            ["Maximum drawdown", float(overview.loc["Maximum Drawdown", "Value"])],
            ["Moderate correction", float(moderate)],
            ["Severe bear market", float(severe)],
            ["", ""],
            ["Separate fixed-income sleeve", ""],
            ["Initial market value", float(fixed_summary["Initial_Portfolio_Value"])],
            ["Weighted modified duration", float(fixed_summary["Weighted_Modified_Duration"])],
            ["Total DV01", float(fixed_summary["Total_DV01_EUR"])],
            ["Fixed-income stress impact", float(fixed_summary["Total_Euro_Impact"])],
            ["", ""],
            ["Data observations", int(quality["Return_Observations"])],
            ["Minimum observation threshold met", bool(quality["Minimum_Observation_Threshold_Met"])],
            ["Historical risk assessment reliable", bool(quality["Historical_Risk_Assessment_Reliable"])],
        ]
        # Clear prior values in the dashboard summary area, preserving styles.
        for row_number in range(5, 25):
            for column_number in (1, 2):
                dashboard.cell(row=row_number, column=column_number).value = None
        for row_number, values in enumerate(dashboard_rows, start=5):
            dashboard.cell(row=row_number, column=1, value=values[0])
            dashboard.cell(row=row_number, column=2, value=values[1])

        dashboard["A24"] = (
            "Note: The equity/bond portfolio and fixed-income sleeve are "
            "separate illustrative demonstrations."
        )
        dashboard["A25"] = (
            "Annualised arithmetic return is not a forecast. Historical risk "
            f"estimates use {quality['Return_Observations']} observations."
        )

        # -------------------------------------------------------------
        # 3.6 Formatting and save
        # -------------------------------------------------------------
        for sheet_name in (
            "Portfolio_Risk",
            "Stress_Testing",
            "Fixed_Income",
            "Data_Inputs",
        ):
            format_worksheet(workbook[sheet_name])

        risk_sheet.column_dimensions["A"].width = 68
        risk_sheet.column_dimensions["B"].width = 18
        risk_sheet.column_dimensions["C"].width = 30
        risk_sheet.column_dimensions["D"].width = 16
        risk_sheet.column_dimensions["E"].width = 29
        risk_sheet.column_dimensions["F"].width = 20

        dashboard["A1"].font = Font(bold=True, size=16, color="17365D")
        dashboard["A2"].font = Font(italic=True, color="666666")
        dashboard["A3"].font = Font(bold=True, color="C00000")
        dashboard.column_dimensions["A"].width = 52
        dashboard.column_dimensions["B"].width = 24

        section_fill = PatternFill("solid", fgColor="17365D")
        section_font = Font(bold=True, size=13, color="FFFFFF")
        for row_number in (5, 13):
            for column_number in (1, 2):
                cell = dashboard.cell(row=row_number, column=column_number)
                cell.fill = section_fill
                cell.font = section_font

        kpi_fill = PatternFill("solid", fgColor="DCE6F1")
        kpi_label_font = Font(bold=True, color="17365D", size=11)
        kpi_value_font = Font(bold=True, color="17365D", size=16)
        for row_number in range(6, 12):
            label_cell = dashboard.cell(row=row_number, column=1)
            value_cell = dashboard.cell(row=row_number, column=2)
            for cell in (label_cell, value_cell):
                cell.fill = kpi_fill
                cell.alignment = Alignment(vertical="center", horizontal="left")
            label_cell.font = kpi_label_font
            value_cell.font = kpi_value_font
            value_cell.alignment = Alignment(horizontal="right", vertical="center")
            dashboard.row_dimensions[row_number].height = 30

        for row_number in (6, 7, 8, 9, 10, 11):
            dashboard.cell(row=row_number, column=2).number_format = "0.00%"
        dashboard["B15"].number_format = '#,##0.00 "EUR"'
        dashboard["B16"].number_format = '0.00 "years"'
        dashboard["B17"].number_format = '#,##0.00 "EUR"'
        dashboard["B18"].number_format = '#,##0.00 "EUR"'

        workbook.save(WORKBOOK_FILE)
        print("Excel dashboard export completed successfully.")
        print(f"Workbook: {WORKBOOK_FILE}")
        print(f"Return observations: {quality['Return_Observations']}")
        print("Worksheets updated: 5")
    finally:
        workbook.close()


if __name__ == "__main__":
    export_dashboard()

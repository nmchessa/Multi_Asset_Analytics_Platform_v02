# Multi-Asset & Private Markets Investment Analytics Platform

**A Python, R, VBA and Excel-based investment analytics project covering portfolio risk, fixed-income analysis, stress testing and independent model validation.**

| Project status | Current release | Validation |
|---|---|---|
| Working analytical prototype | v0.2.0 | 73 tests passed |
| Research and demonstration software | Public GitHub pre-release | 10/10 Python–R checks passed |

## Project Overview

This project aims to develop a modular Multi-Asset Investment Management & Analytics Platform connecting traditional public-market portfolio analytics with alternative-investment and private-markets analysis.

The initial release establishes a working analytical foundation through Python-based portfolio calculations, risk attribution, stress testing and fixed-income analysis, supported by independent R validation, automated tests and Excel reporting.

The longer-term architecture is intended to support two complementary investment environments:

- **Public markets (UCITS):** portfolio construction, performance measurement, market risk, liquidity and investment restrictions.
- **Alternative investments (AIFs):** private equity, private debt, real estate and infrastructure investment analysis, monitoring and performance measurement.

The current release is a working analytical prototype. Advanced portfolio optimisation, the Efficient Frontier and private-markets analytics remain planned development capabilities.

The intended architecture will support the investment lifecycle, from acquisition and portfolio construction through ongoing monitoring, risk management and value creation, to disposal and exit. These represent planned objectives rather than functionality already implemented in the current prototype.

## Table of Contents

1. [Technology Stack](#technology-stack)
2. [Implemented Functionality](#v020-implemented-functionality)
3. [Independent Python–R Model Validation](#independent-pythonr-model-validation)
4. [Excel and VBA](#excel-and-vba)
5. [Testing](#testing)
6. [Quick Start](#quick-start)
7. [R Validation](#r-validation)
8. [Sample Data and Interpretation](#sample-data-and-interpretation)
9. [Methodological Conventions and Limitations](#methodological-conventions-and-limitations)
10. [Repository Structure](#repository-structure)
11. [Demonstration and Technical Review](#demonstration-and-technical-review)
12. [Development Roadmap](#development-roadmap)
13. [Responsible Use](#responsible-use)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Portfolio analytics, risk calculations, stress testing and fixed-income analysis |
| R | Independent statistical and portfolio data validation |
| VBA | Excel dashboard refresh and presentation automation |
| Microsoft Excel | Financial reporting and dashboard visualisation |
| Pytest | Automated testing and software validation |
| Openpyxl | Excel workbook generation and reporting |

The platform uses a modular architecture to separate financial calculations, validation, reporting and presentation.

## v0.2.0: Implemented Functionality

The current release establishes the initial analytical foundation of the platform.

### Python Analytics

Implemented functionality includes:

- Price-panel and portfolio-weight validation.
- Periodic simple returns and per-instrument performance metrics.
- Constant-weight, daily-rebalanced portfolio return series.
- Annualised portfolio risk summaries, including historical Value at Risk (VaR), Expected Shortfall and maximum drawdown.
- Annualised covariance and correlation matrices.
- Portfolio volatility, marginal and component risk attribution, and diversification analysis.
- Scenario-based portfolio stress testing and asset-level stress attribution.
- Fixed-income duration/convexity price-change approximations, DV01 and illustrative bond-portfolio stress calculations.
- Excel reporting and export functions.

### Independent Python–R Model Validation

The platform includes an independent Python–R validation workflow for selected portfolio risk calculations.

The R implementation independently calculates:

- Annualised sample volatility.
- Pearson correlation matrix.
- Annualised covariance matrix, using 252 trading days.

The validation script performs data-quality checks and exports machine-readable results to CSV.

The Python reconciliation engine then:

- Imports the R-generated results.
- Recalculates the corresponding metrics independently in Python.
- Compares volatility, correlation and covariance values.
- Calculates absolute numerical differences.
- Applies a configurable numerical tolerance.
- Identifies missing, duplicated or unsupported results.
- Rejects invalid numerical values and incomplete reconciliation output.

**Verified reconciliation result — 28 December 2026**

| Metric | Comparisons | Result |
|---|---:|---|
| Annualised volatility | 2 | 2 PASS |
| Pearson correlation | 4 | 4 PASS |
| Annualised covariance | 4 | 4 PASS |
| **Total** | **10** | **10 PASS** |

The actual R-exported CSV was reconciled against Python calculations. All ten comparisons passed within the configured tolerance of 1e-8. The largest observed absolute difference was approximately 5.0 × 10⁻¹⁶.

The automated Python test suite also passed: **73 tests**.

**Limitations:** This demonstrates numerical agreement for the tested calculations and dataset; it does not establish statistical reliability, validate every portfolio calculation or constitute independent model approval. The illustrative dataset contains only seven observations across two assets.

### Excel and VBA

The release includes:

- A five-worksheet Excel reporting workbook:
  - Dashboard
  - Portfolio_Risk
  - Stress_Testing
  - Fixed_Income
  - Data_Inputs
- VBA automation limited to presentation-layer refresh tasks.
- Python as the source of portfolio and risk calculations.

The maintained VBA source is available under `VBA/dashboard/RefreshDashboard.bas`. The Excel workbook also contains the embedded VBA project, which was tested in Excel.


## Testing

The project includes pytest-based automated unit and validation tests under `tests/`.

The suite covers:

- Portfolio calculations and validation.
- Covariance and risk calculations.
- Fixed-income stress calculations.
- Model reconciliation.
- Risk attribution.
- Stress testing.
- Portfolio risk reporting and validation hardening.

Run the test suite from the repository root:

```bash
python -m pytest -v
```

The v0.2.0 release was validated with **73 passing tests**.

Tests establish software behaviour for the tested cases; they do not establish the statistical reliability of illustrative sample outputs or production model approval.

## Quick Start

**Requirements:** Python 3.10 or later.

From the repository root, create a virtual environment:

```bash
python -m venv .venv
```

### Windows

```powershell
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -q
```

### macOS/Linux

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

### Excel Dashboard

Run the exporter from the repository root:

```bash
python -m python.reporting.excel_dashboard_export
```

The exporter writes the workbook under `output/reports/`.

Close the workbook in Excel before running the exporter to avoid file-lock errors. The exporter uses `openpyxl`; verify VBA functionality in Excel after any workbook regeneration.

## R Validation

R is an optional dependency for the independent validation workflow.

From the repository root, run:

```bash
Rscript R/model_validation/portfolio_validation.R data/sample/illustrative_returns.csv output/reports/r_validation_results.csv
```

The optional second argument specifies the destination of the exported validation results. The resulting CSV can be reconciled against Python calculations using `reconcile_python_r_results`.

On Windows, use the full path to `Rscript.exe` if it is not available on `PATH`.

## Sample Data and Interpretation

Files in `data/sample/` are **synthetic/illustrative demonstration data**, not market observations.

The current sample contains only seven return observations. Consequently, historical VaR and Expected Shortfall estimates are not statistically reliable and must not be interpreted as forecasts, calibrated risk limits or evidence of expected future performance.

The annualised arithmetic return shown in the demonstration report is a mechanical annualisation of a very short illustrative sample; it is **not a return forecast**.

The fixed-income sleeve is a separate illustrative example and is not part of the 60/40 portfolio risk series. Do not combine the two notional amounts as though they represented one reconciled portfolio.

### Included Sample Datasets

| File | Purpose |
|---|---|
| `illustrative_prices.csv` | Synthetic price observations used for portfolio analytics demonstrations |
| `illustrative_returns.csv` | Synthetic return observations used for independent Python–R validation |

Both datasets are illustrative and do not represent actual market observations or investment holdings.

## Methodological Conventions and Limitations

The current implementation follows these conventions:

- Simple percentage returns; missing prices are not forward-filled.
- Constant portfolio weights are applied each observation period (daily rebalancing), rather than buy-and-hold weight drift.
- Annualisation convention: 252 trading days unless explicitly overridden.
- Historical VaR and Expected Shortfall are empirical, one-period historical estimates.
- Bond price sensitivity uses a duration/convexity approximation. The combined rate/spread shock example is simplified and is not a calibrated spread-risk or full repricing model.
- FX conversion, transaction costs, taxes, accrued interest, cash-flow/YTM pricing, curve/key-rate duration, spread duration, liquidity modelling and derivatives pricing are not implemented.
- Inputs, units, currencies, sources and as-of dates must be independently checked before any real-world use.

See `documentation/methodologies/Initial_Analytics_Methodology.md` for further detail and `documentation/Platform_Architecture.md` for the longer-term architecture.

## Repository Structure

```text
Multi_Asset_Analytics_Platform/
│
├── data/
│   └── sample/
│       ├── illustrative_prices.csv
│       └── illustrative_returns.csv
│
├── documentation/
│   ├── methodologies/
│   │   └── Initial_Analytics_Methodology.md
│   └── Platform_Architecture.md
│
├── output/
│   └── reports/
│       ├── Multi_Asset_Portfolio_Dashboard_v0_2.xlsm
│       └── r_validation_results.csv
│
├── python/
│   ├── core/
│   ├── investment_analytics/
│   └── reporting/
│
├── R/
│   └── model_validation/
│       └── portfolio_validation.R
│
├── tests/
│
├── VBA/
│   └── dashboard/
│       └── RefreshDashboard.bas
│
├── requirements.txt
├── .gitignore
├── .gitattributes
└── README.md
```

## Demonstration and Technical Review

The v0.2.0 release provides several complementary ways to inspect the platform.

### Financial Analytics

Review the Python source modules covering portfolio calculations, risk attribution, stress testing and fixed-income analytics.

### Independent Model Validation

Inspect the R validation implementation, exported CSV results and Python reconciliation engine.

### Software Testing

Run the automated test suite using:

```bash
python -m pytest -v
```

### Excel Reporting

Open `output/reports/Multi_Asset_Portfolio_Dashboard_v0_2.xlsm` to inspect the Excel reporting environment.

The maintained VBA source is available separately under `VBA/dashboard/RefreshDashboard.bas`.

The current demonstration is based on synthetic sample data. All calculations, assumptions and limitations should be reviewed before interpreting the outputs.

## Development Roadmap

The platform is being developed progressively. The capabilities below describe the intended development direction and must not be interpreted as functionality already available in the current release.

### v0.2.0 — Working Analytical Prototype

**Status: Implemented analytical prototype**

The current release establishes the technical and analytical foundations:

- Python-based portfolio analytics and risk calculations.
- Portfolio performance, volatility, covariance and correlation analysis.
- Risk attribution, diversification and scenario-based stress testing.
- Fixed-income duration, convexity and DV01 analytics.
- Independent Python–R reconciliation for selected risk calculations.
- Automated Python test suite.
- Excel reporting workbook and VBA presentation automation.

The current implementation is a research and demonstration prototype. Its datasets, assumptions and analytical limitations are documented.

### v0.3 — Portfolio Construction and Optimisation

**Status: Planned development**

The next development stage will extend the platform from portfolio measurement to portfolio construction and allocation analysis.

Planned capabilities:

- Equal-weight and constant-weight portfolio construction.
- Minimum-variance optimisation.
- Mean–variance optimisation.
- Maximum Sharpe ratio optimisation.
- Risk-parity allocation.
- Efficient Frontier generation and visualisation.
- Interactive allocation exploration along the Efficient Frontier.
- Comparison of existing, benchmark and optimised portfolios.
- Investment constraints, including weight limits and long-only allocations.
- Target-return and target-volatility portfolio construction.
- Expanded optimisation tests and independent calculation validation.

The Efficient Frontier will be based on documented expected-return assumptions, covariance estimates and portfolio constraints. Optimised allocations will be presented as analytical outputs, not automatic investment recommendations.

### v0.4 — Advanced Public-Market Analytics

**Status: Planned development**

The public-markets module will be expanded to include:

- Performance attribution by asset class, instrument, sector and geography.
- Benchmark-relative performance and tracking error.
- Sharpe, Sortino and information ratios.
- Expanded market, credit, liquidity, concentration, FX and interest-rate risk.
- Herfindahl–Hirschman Index (HHI) concentration analysis.
- Geographic and sector exposure monitoring.
- Liquidity analysis and portfolio rebalancing.
- Backtesting and additional stress scenarios.
- Improved data ingestion, data quality and reporting controls.

### v0.5 and Beyond — Alternative and Private Markets

**Status: Planned development — strategic development area**

A dedicated alternative-investment analytics module will extend the platform into fund-level and investment-level monitoring across private markets.

**Fund performance and monitoring**

- IRR and MOIC.
- DPI, RVPI and TVPI.
- Fund-level performance monitoring.
- Benchmark and vintage-year comparisons, subject to data availability.

**Capital activity and liquidity**

- Commitments and unfunded commitments.
- Capital calls and distributions.
- Cash-flow forecasting.
- J-curve analysis.
- Capital deployment and realisation monitoring.

**NAV and valuation analytics**

- NAV bridges and valuation movements.
- Write-ups and write-downs.
- Portfolio-company and underlying-investment monitoring.
- Valuation assumptions and supporting documentation.

**Private equity**

- Acquisition screening and underwriting.
- Deal-level investment analysis.
- Portfolio-company performance monitoring.
- Leverage and value-creation analysis.
- Exit scenarios and realisation analysis.

**Private debt**

- Loan-level exposure and portfolio monitoring.
- Yield, maturity and repayment analysis.
- Credit quality and concentration.
- Covenant monitoring.
- Default and recovery scenario analysis.

### Longer-Term Objective — Consolidated Multi-Asset Platform

The longer-term objective is to connect public and private-market analytics within a consolidated investment-management framework.

This may include:

- Consolidated public- and private-market exposure analysis.
- Look-through exposure by issuer, sector and geography.
- Combined liquidity and concentration monitoring.
- Public/private portfolio construction and allocation analysis.
- Investment lifecycle analytics covering acquisition, monitoring, value creation and disposal.
- Expanded model governance, auditability and reproducibility.

Public-market optimisation and private-market portfolio construction require different assumptions and methodologies. In particular, private-market valuation frequency, cash-flow timing and illiquidity must be considered before combining private assets with liquid portfolios.

**Roadmap disclaimer:** Planned capabilities are subject to implementation, testing and validation. Their inclusion in this roadmap does not mean they are available in the current release.

## Responsible Use

This is a research and demonstration prototype. It has not been approved for production use, regulatory reporting, client reporting, trading, valuation sign-off or investment decisions.

Users are responsible for validating source data, assumptions, calculations and outputs independently.

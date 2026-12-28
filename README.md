# Multi-Asset & Private Markets Investment Analytics Platform

**Current release:** v0.2 is a working analytical prototype with implemented
Python analytics, independent R validation, automated tests and Excel reporting.

**Development status:** Portfolio construction, optimisation, the Efficient
Frontier, expanded risk analytics and private-markets capabilities are planned
for subsequent releases. These capabilities are not represented as implemented
in v0.2.


## Overview

This repository contains a working Python-based portfolio analytics prototype, an independent R validation script, an Excel reporting workbook, and a set of automated tests. It demonstrates selected investment analytics and reporting workflows across public-market portfolio risk and fixed-income sensitivity.

The long-term objective is to develop an institution-grade Multi-Asset Investment Management & Analytics Platform supporting both **UCITS (public markets)** and **Alternative Investment Funds (AIFs)**.

The platform will comprise two complementary analytical divisions: a UCITS-focused public-markets environment covering portfolio construction, market risk, performance, liquidity and investment restrictions; and an alternative-investments environment covering AIF structures and strategies such as private equity, private debt, real estate and infrastructure.

The intended architecture will support the investment lifecycle, from acquisition and portfolio construction through ongoing monitoring, risk management and value creation, to disposal and exit. Dedicated analytical, monitoring and reporting capabilities will be developed progressively through subsequent releases. These represent planned objectives rather than functionality already implemented in the current prototype.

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
## v0.2: implemented functionality

### Python analytics
- Price-panel and portfolio-weight validation.
- Periodic simple returns and per-instrument performance metrics.
- Constant-weight, daily-rebalanced portfolio return series.
- Annualised portfolio risk summaries, including historical VaR, Expected Shortfall and maximum drawdown.
- Annualised covariance and correlation matrices.
- Portfolio volatility, marginal/component risk attribution and diversification analysis.
- Scenario-based portfolio stress testing and asset-level stress attribution.
- Fixed-income duration/convexity price-change approximations, DV01 and illustrative bond-portfolio stress calculations.
- Excel reporting/export functions.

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
- A five-worksheet Excel reporting workbook: Dashboard, Portfolio_Risk, Stress_Testing, Fixed_Income and Data_Inputs.
- VBA is limited to presentation-layer refresh tasks. Core financial calculations remain in Python.
- The maintained VBA source is in `VBA/dashboard/RefreshDashboard.bas`. Import this source into the workbook's VBA project if the embedded workbook module is not current.

### Testing
- Pytest-based automated unit and validation tests are included under `tests/`.
- Tests establish software behaviour for the tested cases; they do not establish the statistical reliability of illustrative sample outputs or production model approval.


## Quick start

Requirements: Python 3.10 or later.

From the repository root, create a virtual environment:

```bash
python -m venv .venv
```

### Windows

```bash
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

### Excel dashboard

Run the exporter from the repository root:

```bash
python -m python.reporting.excel_dashboard_export
```

The exporter writes the workbook under `output/reports/`.

Close the workbook in Excel before running the exporter to avoid file-lock errors. The exporter uses `openpyxl`; verify VBA functionality in Excel after any workbook regeneration.


## R validation

R is an optional dependency for the independent validation workflow.

From the repository root, run:

```bash
Rscript R/model_validation/portfolio_validation.R data/sample/illustrative_returns.csv output/reports/r_validation_results.csv
```

The optional second argument specifies the destination of the exported validation results. The resulting CSV can be reconciled against Python calculations using `reconcile_python_r_results`.

On Windows, use the full path to `Rscript.exe` if it is not available on `PATH`.


## Sample data and interpretation

Files in `data/sample/` are **synthetic/illustrative demonstration data**, not market observations. The current sample contains only seven return observations. Consequently, historical VaR and Expected Shortfall estimates are not statistically reliable and must not be interpreted as forecasts, calibrated risk limits, or evidence of expected future performance.

The annualised arithmetic return shown in the demonstration report is a mechanical annualisation of a very short illustrative sample; it is **not a return forecast**. The fixed-income sleeve is a separate illustrative example and is not part of the 60/40 portfolio risk series. Do not combine the two notional amounts as though they represented one reconciled portfolio.


### Included sample datasets

| File | Purpose |
|---|---|
| `illustrative_prices.csv` | Synthetic price observations used for portfolio analytics demonstrations |
| `illustrative_returns.csv` | Synthetic return observations used for independent Python–R validation |

Both datasets are illustrative and do not represent actual market observations or investment holdings.


## Methodological conventions and limitations

- Simple percentage returns; missing prices are not forward-filled.
- Constant portfolio weights are applied each observation period (daily rebalancing), rather than buy-and-hold weight drift.
- Annualisation convention: 252 trading days unless explicitly overridden.
- Historical VaR and Expected Shortfall are empirical, one-period historical estimates.
- Bond price sensitivity uses a duration/convexity approximation. The combined rate/spread shock example is simplified and is not a calibrated spread-risk or full repricing model.
- FX conversion, transaction costs, taxes, accrued interest, cash-flow/YTM pricing, curve/key-rate duration, spread duration, liquidity modelling and derivatives pricing are not implemented.
- Inputs, units, currencies, sources and as-of dates must be independently checked before any real-world use.

See `documentation/methodologies/Initial_Analytics_Methodology.md` for further detail and `documentation/Platform_Architecture.md` for the longer-term architecture.

## Repository structure

.
├── data/
│   └── sample/
├── documentation/
│   ├── methodologies/
│   └── Platform_Architecture.md
├── output/
│   └── reports/
├── python/
│   ├── core/
│   ├── investment_analytics/
│   └── reporting/
├── R/
│   └── model_validation/
├── tests/
├── VBA/
│   └── dashboard/
├── requirements.txt
├── .gitignore
└── README.md

## Demonstration and Technical Review

The v0.2 release provides several complementary ways to inspect the platform.

### Financial analytics
Review the Python source modules covering portfolio calculations,
risk attribution, stress testing and fixed-income analytics.

### Independent model validation
Inspect the R validation implementation, exported CSV results
and Python reconciliation engine.

### Software testing
Run the automated test suite using:

`python -m pytest -v`

### Excel reporting
Open `output/reports/Multi_Asset_Portfolio_Dashboard_v0_2.xlsm`
to inspect the Excel reporting environment.

The maintained VBA source is available separately under
`VBA/dashboard/RefreshDashboard.bas`.

The current demonstration is based on synthetic sample data.
All calculations, assumptions and limitations should be reviewed
before interpreting the outputs.

## Development Roadmap

The platform is being developed progressively. The capabilities below describe
the intended development direction and must not be interpreted as functionality
already available in the current release.

### v0.2 — Working Analytical Prototype
**Status: Implemented analytical prototype**

The current release establishes the technical and analytical foundations:

- Python-based portfolio analytics and risk calculations.
- Portfolio performance, volatility, covariance and correlation analysis.
- Risk attribution, diversification and scenario-based stress testing.
- Fixed-income duration, convexity and DV01 analytics.
- Independent Python–R reconciliation for selected risk calculations.
- Automated Python test suite.
- Excel reporting workbook and VBA presentation automation.

The current implementation is a research and demonstration prototype.
Its datasets, assumptions and analytical limitations are documented.

### v0.3 — Portfolio Construction and Optimisation
**Status: Planned development**

The next development stage will extend the platform from portfolio measurement
to portfolio construction and allocation analysis.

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

The Efficient Frontier will be based on documented expected-return assumptions,
covariance estimates and portfolio constraints. Optimised allocations will be
presented as analytical outputs, not automatic investment recommendations.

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

### v0.5 and beyond — Alternative and Private Markets
**Status: Planned development — strategic development area**

A dedicated alternative-investment analytics module will extend the platform
into fund-level and investment-level monitoring across private markets.

Planned capabilities:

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

The longer-term objective is to connect public and private-market analytics
within a consolidated investment-management framework.

This may include:

- Consolidated public- and private-market exposure analysis.
- Look-through exposure by issuer, sector and geography.
- Combined liquidity and concentration monitoring.
- Public/private portfolio construction and allocation analysis.
- Investment lifecycle analytics covering acquisition, monitoring,
  value creation and disposal.
- Expanded model governance, auditability and reproducibility.

Public-market optimisation and private-market portfolio construction require
different assumptions and methodologies. In particular, private-market
valuation frequency, cash-flow timing and illiquidity must be considered before
combining private assets with liquid portfolios.

**Roadmap disclaimer:** Planned capabilities are subject to implementation,
testing and validation. Their inclusion in this roadmap does not mean they are
available in the current release.
## Responsible use

This is a research and demonstration prototype. It has not been approved for production use, regulatory reporting, client reporting, trading, valuation sign-off or investment decisions. Users are responsible for validating source data, assumptions, calculations and outputs independently.

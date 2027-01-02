# Multi-Asset & Private Markets Investment Analytics Platform

**Project:** Multi-Asset & Private Markets Investment Analytics Platform
**Published baseline:** v0.2
**Current development target:** v0.3 — Consolidated Portfolio Analytics
**Status:** Research and demonstration software

---

## 1. Project vision

The Multi-Asset & Private Markets Investment Analytics Platform is a modular research and demonstration project exploring portfolio analytics, investment risk, fixed-income analysis, portfolio construction and private-market investment monitoring.

The long-term objective is to develop a consolidated analytical environment supporting:

- **Public markets and UCITS:** portfolio construction, performance measurement, market risk, liquidity, investment restrictions and reporting.
- **Treasury and fixed income:** cash and liquidity analysis, bond risk, interest-rate sensitivity, credit exposure and portfolio monitoring.
- **Alternative investments and AIFs:** private equity, private debt, real estate and infrastructure investment analysis.
- **Investment lifecycle analysis:** acquisition and underwriting, portfolio monitoring, value creation, valuation and disposal.

The platform is being developed incrementally. This README distinguishes functionality implemented and tested in the published baseline from current development and approved future roadmap items. Roadmap inclusion does not imply that a capability is already available.

## 2. Release status at a glance

| Release / workstream | Status | Description |
|---|---|---|
| v0.2 — Analytical foundation | Published | Python analytics, selected R validation, automated tests and Excel/VBA reporting |
| v0.3 — Consolidated Portfolio Analytics | In development | Institutional dashboard and integration of the €500,000 portfolio alternatives |
| v0.4 — Advanced Public-Markets Analytics | Planned | Advanced risk, optimisation, simulation, attribution and automated daily data refresh |
| v0.5 — Private-Markets Analytics | Planned | Private-equity, private-debt, fund cash-flow, valuation and investment lifecycle analytics |
| v0.6 — Institutional & AIFM Analytics | Planned | Expanded fund-level risk, governance, data lineage and reporting support |
| Longer-term objective | Strategic direction | Consolidated public- and private-market investment analytics |

### Current v0.3 data status

The v0.3 workstream is connecting the existing analytics engine to a new institutional-style dashboard and a defined €500,000 portfolio.

The current market-data collection has successfully downloaded historical adjusted-price series for five ETFs from Yahoo Finance through `yfinance`. The files have passed the current structural validation checks. This is not yet a complete consolidated portfolio dataset:

- The five downloaded ETF histories require ongoing source and numerical quality review.
- A potentially erroneous iShares Automation & Robotics observation dated 24 October 2025 is documented as an outstanding data-quality exception and is not approved for unqualified use.
- The BNP Paribas Easy ECPI Global ESG Infrastructure listing/ticker mapping remains unresolved.
- Bond price/total-return histories and the cash-return assumption have not yet been integrated.
- The two portfolio alternatives have not yet been fully reconciled to all dashboard calculations.

Accordingly, the five-ETF data collection must not be represented as complete historical coverage for the full €500,000 portfolio.

## 3. Product objectives and portfolio demonstration

The current portfolio integration work uses two selectable alternatives, each representing a notional consolidated portfolio of €500,000.

| Asset class | Intermediate 25 | Defensive 30 |
|---|---:|---:|
| Equities | €356,250 (71.25%) | €332,500 (66.50%) |
| Bonds | €118,750 (23.75%) | €142,500 (28.50%) |
| Cash reserve | €25,000 (5.00%) | €25,000 (5.00%) |
| **Total** | **€500,000 (100%)** | **€500,000 (100%)** |

The target holdings structure is five ETFs, six bonds and cash. The portfolio instrument register is the working source for the intended holdings, identifiers and scenario allocations. Individual instrument identifiers, market-data availability and security terms must be verified before they are used in calculations.

The two alternatives are intended to be selectable scenarios in the dashboard. Selecting a scenario should update all dependent allocations, performance series, risk measures, stress results and visualisations. This behaviour is a v0.3 acceptance requirement; it must not be claimed as complete until implemented and tested.

## 4. Technology stack

| Technology | Intended role |
|---|---|
| Python | Portfolio analytics, risk calculations, data processing, stress testing and fixed-income analysis |
| R | Independent statistical and portfolio-model validation |
| VBA | Excel presentation-layer refresh and automation |
| Microsoft Excel | Supplementary reporting and dashboard workbook |
| pytest | Automated software and calculation tests |
| pandas / NumPy | Data processing and numerical calculations |
| openpyxl | Excel workbook generation and reporting |
| Streamlit | Interactive dashboard interface |
| Plotly | Interactive charts and analytical visualisations |

The architecture separates financial calculations, data processing, validation, reporting and presentation. Python is the primary calculation environment; R provides an independent implementation for selected validation checks. VBA is limited to Excel presentation and automation rather than being the primary calculation engine.

## 5. v0.2 — Published analytical foundation

The published v0.2 baseline contains a working Python-based portfolio analytics prototype, an independent R validation workflow, automated tests and an Excel/VBA reporting deliverable.

### 5.1 Python analytics implemented

The v0.2 codebase includes:

- Price-panel and portfolio-weight validation.
- Periodic simple returns and per-instrument performance metrics.
- Constant-weight, daily-rebalanced portfolio return series.
- Annualised portfolio risk summaries, including historical VaR, Expected Shortfall and maximum drawdown.
- Annualised covariance and correlation matrices.
- Portfolio volatility, marginal and component risk attribution, and diversification analysis.
- Scenario-based portfolio stress testing and asset-level stress attribution.
- Fixed-income duration/convexity price-change approximations, DV01 and illustrative bond-portfolio stress calculations.
- Excel reporting/export functions.

### 5.2 Independent Python–R model validation

The project includes an independent Python–R validation workflow for selected portfolio risk calculations.

The R implementation independently calculates:

- Annualised sample volatility.
- Pearson correlation matrix.
- Annualised covariance matrix using 252 trading days.

The validation workflow exports machine-readable results to CSV. The Python reconciliation engine imports those results, independently recalculates corresponding metrics, compares volatility, correlation and covariance, calculates absolute differences, applies a configurable numerical tolerance and identifies incomplete or invalid results.

**Recorded reconciliation result — 28 December 2026**

| Metric | Comparisons | Result |
|---|---:|---|
| Annualised volatility | 2 | 2 PASS |
| Pearson correlation | 4 | 4 PASS |
| Annualised covariance | 4 | 4 PASS |
| **Total** | **10** | **10 PASS** |

All ten recorded comparisons passed within the configured tolerance of `1e-8`. The largest recorded absolute difference was approximately `5.0 × 10⁻¹⁶`.

The recorded automated Python test suite result was **73 tests passed**.

These results demonstrate numerical agreement for the tested calculations and dataset. They do not establish statistical reliability, validate every portfolio calculation or constitute independent model approval. The illustrative validation dataset contains seven observations across two assets.

### 5.3 Excel and VBA

The historical v0.2 Excel/VBA reporting workbook has been moved to the private repository archive; it is not part of the current public demonstration. The maintained VBA source remains public for technical review. The v0.2 workbook contained five worksheets:

- `Dashboard`
- `Portfolio_Risk`
- `Stress_Testing`
- `Fixed_Income`
- `Data_Inputs`

VBA is used for presentation-layer refresh tasks. Core financial calculations remain in Python. The maintained VBA source is:

`VBA/dashboard/RefreshDashboard.bas`

Import this source into the workbook's VBA project if the embedded workbook module is not current.

### 5.4 Testing

Pytest-based automated unit and validation tests are included under `tests/`. Tests establish software behaviour for the tested cases; they do not establish the statistical reliability of illustrative sample outputs or production model approval.

## 6. v0.3 — Consolidated Portfolio Analytics

**Status: In development. This is the immediate delivery priority.**

The v0.3 objective is to deliver a substantially more complete, interactive and demonstrable portfolio analytics dashboard, connected to the existing calculation modules and the two €500,000 portfolio alternatives.

The dashboard is the primary visual showcase. The Excel/VBA workbook remains a supplementary reporting and automation deliverable.

### 6.1 Dashboard design requirements

The dashboard is intended to follow the approved institutional-style design reference:

- Deep navy background (`#061B2B`).
- Navy analytical panels (`#0B263B`).
- Turquoise (`#20D9BD`) and blue (`#2699E6`) accents.
- Red risk indicators (`#FF6675`).
- Navigation sidebar and clear portfolio/scenario selection.
- Compact, information-dense panels and consistent typography.

The target layout includes:

1. Header, portfolio identification, version and as-of date.
2. Navigation sidebar.
3. Scenario selector and seven KPI cards.
4. Cumulative performance, asset allocation and geographic diversification.
5. Key risk metrics, correlation matrix, risk categories and concentration.
6. Risk contribution, stress testing and fixed-income metrics.

### 6.2 Portfolio and analytics requirements

The v0.3 acceptance scope includes:

- Intermediate 25 and Defensive 30 as selectable portfolio scenarios.
- €500,000 consolidated portfolio structure.
- Five ETF positions, six bond positions and cash, using the approved instrument register.
- Historical performance and return analytics, subject to validated data coverage.
- Annualised return and volatility calculations with clearly stated methodology and sample period.
- Covariance and correlation analysis.
- Marginal and component risk contribution and diversification analysis.
- Asset-class allocation and instrument-level exposure.
- Geographic and issuer look-through where sufficiently reliable holdings data is available.
- Credit, liquidity, counterparty and concentration risk indicators, with transparent treatment of data limitations.
- Scenario-based stress testing and asset-level stress attribution.
- Fixed-income duration, convexity and DV01 analytics based on reconciled bond positions and documented assumptions.
- Portfolio optimisation and Efficient Frontier exploration, subject to implemented, tested and documented expected-return assumptions, covariance estimates and constraints.
- Python–R reconciliation for selected calculations where independent validation is applicable.
- Data-quality reporting, source information, as-of dates and methodology disclosures.

Changing the selected portfolio scenario must update all relevant calculations and visualisations. The dashboard must not mix illustrative figures with actual portfolio results.

### 6.3 v0.3 data and interpretation controls

- Historical ETF downloads are third-party research data and must be identified by source and as-of date.
- Historical Yahoo Finance downloads are not a live or streaming market-data feed and are not guaranteed executable prices.
- Missing observations must not be silently replaced with zero returns. Any permitted treatment must be documented and tested.
- Potentially erroneous observations must be quarantined or corrected only through a documented, traceable process.
- The BNP Paribas infrastructure ETF identifier and listing must be reconciled before its prices are used.
- Bond histories, accrued interest, cash-return assumptions and currency treatment must be documented before consolidated portfolio performance is presented.
- Where reliable issuer or geographic look-through data is unavailable, the dashboard must show the limitation rather than fabricate exposure.
- Portfolio outputs must identify the relevant sample period, calculation convention and data coverage.

### 6.4 v0.3 completion criteria

The release is considered demonstrable when:

- Both portfolio alternatives load from the approved instrument register and reconcile to €500,000.
- The scenario selector updates all dependent dashboard components.
- Dashboard figures reconcile to the underlying Python calculation outputs.
- The existing calculation modules are reused where appropriate rather than unnecessarily rebuilt.
- Data sources, missing data, exceptions and calculation assumptions are documented.
- Relevant automated tests pass and material calculations have independent checks where appropriate.
- The dashboard matches the approved visual design closely enough to serve as the principal project showcase.
- README, methodology documentation, release notes and screenshots accurately describe the delivered functionality.

## 7. Development roadmap

All items below are planned unless explicitly identified as implemented in the release sections above.

### v0.4 — Advanced Public-Markets Analytics

**Status: Planned**

Extend public-markets analytics beyond the v0.3 portfolio demonstration:

- Monte Carlo portfolio simulations.
- Advanced portfolio optimisation and allocation constraints.
- Scenario and sensitivity analysis.
- Expanded downside-risk analysis, including VaR and CVaR enhancements.
- Performance attribution by asset class, instrument, sector and geography, subject to data availability.
- Benchmark-relative performance, tracking error and information ratios.
- Sharpe and Sortino ratios.
- Expanded market, credit, liquidity, concentration, FX and interest-rate risk.
- Backtesting and additional stress scenarios.
- Automated daily market-data refresh and improved ingestion controls.
- Expanded data-quality monitoring, reporting and reproducibility.

Automated daily refresh is distinct from real-time streaming. A licensed real-time market-data feed is a separate integration requiring provider assessment, commercial access and additional controls.

### v0.5 — Private-Markets Analytics

**Status: Planned**

Develop dedicated fund-level and investment-level analytical capabilities across private markets.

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
- LBO and transaction modelling.
- Portfolio-company performance monitoring.
- Leverage and value-creation analysis.
- Exit scenarios and realisation analysis.

**Private debt**
- Loan-level exposure and portfolio monitoring.
- Yield, maturity and repayment analysis.
- Credit quality and concentration.
- Covenant monitoring.
- Default and recovery scenario analysis.

**Real estate and infrastructure**
- Asset-level valuation and cash-flow analysis.
- Income and operating performance monitoring.
- Financing and leverage analysis.
- Project and asset lifecycle monitoring.
- Exit and realisation analysis.

### v0.6 — Institutional & AIFM Analytics

**Status: Planned**

Extend the platform with institutional monitoring and governance capabilities:

- Fund-level risk and exposure monitoring.
- Leverage and commitment monitoring.
- Counterparty-risk analysis.
- Fund liquidity monitoring and forecasting.
- Concentration and look-through exposure.
- AIFM and investment-management reporting support.
- Regulatory reporting support, subject to separate requirements mapping and validation.
- Data lineage, audit trails and model governance.
- Expanded portfolio, fund and management reporting.
- External system and data-provider integration.

Regulatory reporting support must not be represented as regulatory compliance or an approved reporting system without the necessary implementation, control framework and independent validation.

### Longer-term objective — Consolidated Multi-Asset & Private-Markets Platform

**Status: Strategic direction**

Connect public- and private-market analytics within a consolidated investment-management framework:

- Consolidated public- and private-market exposure analysis.
- Look-through exposure by issuer, sector and geography.
- Combined liquidity and concentration monitoring.
- Public/private portfolio construction and allocation analysis.
- Investment lifecycle analytics covering acquisition, monitoring, value creation and disposal.
- Expanded model governance, auditability and reproducibility.
- Integration with appropriate external market-data, fund-data and financial systems.

Public-market optimisation and private-market portfolio construction require different assumptions and methodologies. Private-market valuation frequency, cash-flow timing, capital commitments and illiquidity must be considered before combining private assets with liquid portfolios.

## 8. Data sources and market-data policy

The platform distinguishes between data collection, data refresh and real-time market-data services.

| Capability | Status |
|---|---|
| Synthetic/illustrative sample datasets in v0.2 | Included |
| Historical ETF price collection for the v0.3 workstream | Downloaded for five ETFs; quality review and portfolio integration remain in progress |
| Manual historical data download | Available through the current development script, subject to source availability |
| Automated scheduled daily refresh | Planned for v0.4 |
| Licensed real-time streaming market data | Longer-term integration; not implemented |

Yahoo Finance via `yfinance` is a third-party research-data source. Prices may contain errors, can be revised and are not guaranteed executable prices. Security identifiers and ticker mappings must be checked independently. The source, retrieval date, price field, currency and data limitations should be retained with each dataset.

The current v0.3 ETF collection excludes the BNP Paribas infrastructure holding pending listing verification. Bond and cash histories are not part of that ETF collection.

## 9. Installation and execution

Requirements: Python 3.10 or later.

From the repository root, create and activate a virtual environment.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -q


## 10. Interactive dashboard — v0.3 preview

The repository now includes the first consolidated-portfolio dashboard candidate at `dashboard/app.py`. It uses the existing portfolio instrument register, exposure register, sector taxonomy crosswalk and bond reference register, and provides five workspaces: Portfolio Overview, Exposure Analytics, Fixed Income, Data Quality, and Performance & Risk.

The dashboard is an analytical preview, not a completed or production-ready risk system. It reconciles the two €500,000 allocation scenarios and presents sourced exposure and reference-data information while explicitly marking full-portfolio performance, statistical risk, and market-based bond valuation metrics as unavailable until the required complete and validated return and valuation inputs are integrated. Provisional classifications and outstanding instrument-data checks remain disclosed in the interface.

Run locally from the repository root:

```powershell
python -m pip install -r requirements.txt
streamlit run dashboard/app.py
```

The dashboard candidate has passed a Python syntax compilation check. Runtime validation against a fully provisioned environment and the complete project test suite remains required before describing this dashboard as a validated release. The original dashboard design reference remains preserved; this file is a separate v0.3 implementation candidate.


## 11. Development update — 29–30 December 2026

### Completed / published

- Published a separate v0.3 dashboard candidate in `dashboard/app.py`, with supporting run instructions in `dashboard/README.md`.
- Added five analytical workspaces: Portfolio Overview, Exposure Analytics, Fixed Income, Data Quality, and Performance & Risk.
- Connected the dashboard candidate to the consolidated portfolio and instrument reference data already present in the repository.
- Made data-quality exceptions and unavailable analytics visible rather than filling gaps with unsupported estimates. In particular, full-portfolio return/risk statistics and market-based bond valuation measures remain withheld pending complete, validated inputs.
- Preserved the original dashboard design reference as a separate reference; the v0.3 candidate does not replace it.
- Confirmed that the public repository is intended to be the clean, employer-facing showcase, while the private repository is intended to retain development history, working material, raw research, backups and continuity records.

The dashboard is a preview implementation. Its publication does not establish runtime validation, full scenario-driven calculation integration, or production approval.

### Immediate next milestone — v0.3 demonstrable release

1. Run the dashboard in the target Windows environment and resolve runtime/dependency issues.
2. Run the complete Python test suite and the applicable R validation/reconciliation checks against the current repository state.
3. Reconcile both portfolio scenarios to the approved €500,000 instrument register and confirm that the scenario selector updates every dependent view.
4. Integrate only validated performance, risk and bond analytics; retain explicit unavailable states for any unresolved inputs.
5. Check dashboard calculations against the underlying Python outputs, including fixed-income assumptions and data-quality exceptions.
6. Refresh screenshots, methodology notes and release documentation so an employer can run the dashboard and understand precisely what is implemented versus planned.

### Repository separation and continuity

The intended repository responsibilities are:

- **Public repository:** essential runnable code, approved reference inputs required by the demonstration, tests, methodology, concise release notes and the employer-facing dashboard. Do not publish private working notes, raw research dumps, credentials, temporary files or indiscriminate backups.
- **Private repository:** complete development record, raw and intermediate datasets, research evidence, temporary working files, backups, superseded versions, recovery material, detailed decision logs and session handover notes.

Migration between repositories must be deliberate and traceable. Preserve original evidence until a duplicate or superseded file has been verified. Do not delete or overwrite the canonical dashboard reference. Do not publish unverified analytical outputs or sensitive/private material.

### Session continuity record

At the end of each work session, update the private development log with:
- last verified commit and working branch for each repository;
- files added, changed, moved or archived, with reasons;
- tests and validations actually run, their results and any failures;
- unresolved data-quality, instrument-mapping and modelling assumptions;
- next concrete task, prerequisites and relevant source files.

Before starting a task, check this record and the existing files/commits to avoid repeating completed work. This continuity record is maintained in the private repository; this public README contains only the concise project status and public next milestone.


## Fixed-income cashflow methodology

The project-level methodology note for contractual payment dates, issuer-specific business-day conventions, clean/dirty prices, accrued interest, coupon reinvestment and principal treatment is available in [Fixed_Income_Cashflow_Methodology.md](documentation/methodologies/Fixed_Income_Cashflow_Methodology.md). This is a research and demonstration methodology note, not a claim of production validation.


> **Project status — 2 January 2027**  
> This public repository remains the v0.2 analytical prototype. The AETHEL consolidated-portfolio and dashboard work is continuing in the separate private development repository; it is not included in this public release and is not represented as production-ready. The public baseline and its documented limitations remain unchanged. See [the public development-status note](documentation/development/PROJECT_STATUS_2027-01-02.md).

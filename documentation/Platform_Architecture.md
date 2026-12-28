# Platform Architecture & Functional Specification

> **Status:** Target-state architecture and functional design. Sections describing private-market deal lifecycle, value creation, optimisation, Treasury/collateral and model governance are roadmap specifications; they are not claims that these capabilities are implemented in v0.2. See the repository README and v0.2 methodology for the implemented scope and limitations.


## A. Common analytical workflow

1. Ingest source data and preserve original files.
2. Validate schema, dates, identifiers, units, currencies and completeness.
3. Enrich with reference data and classifications.
4. Calculate instrument-, asset-, fund-, deal- and portfolio-level metrics.
5. Run scenarios, sensitivities and optimisation under explicit constraints.
6. Produce decision outputs with assumptions, evidence and limitations.
7. Monitor actual outcomes against baseline and investment thesis.
8. Retain run metadata, versioning and review/approval records.

## B. Deal lifecycle data model

Each private-market deal should have:
- Deal ID, fund ID, asset ID, strategy, sector, geography and currency.
- Investment date, entry status, ownership percentage and investment structure.
- Entry valuation, enterprise/equity value bridge and invested capital.
- Investment thesis, baseline business plan and underwriting assumptions.
- Financing structure, debt tranches, covenants and maturity profile.
- Value-creation initiatives, owners, milestones, costs and expected benefits.
- Monthly/quarterly actuals, forecasts and variance explanations.
- Valuation history, methodology, inputs, reviewer and valuation date.
- Risk register, mitigants, early-warning indicators and escalation status.
- Buyer universe, exit routes, readiness score and saleability assessment.
- Exit scenarios, expected proceeds, costs, timing, probability and investor returns.

## C. Value creation and exit framework

For each PE, private debt, real estate or infrastructure investment:
1. Establish entry thesis and baseline.
2. Identify buyer-relevant value drivers.
3. Build initiatives with quantified costs, benefits, timing and dependencies.
4. Monitor internal factors management can influence.
5. Monitor external factors that influence value, buyer appetite and execution.
6. Update valuation and exit scenarios.
7. Compare hold, acquire/add-on, restructure/refinance, partial exit and full disposal.
8. Track realised outcomes against the original investment case.

### Internal factors
Financial reporting quality, revenue and EBITDA growth, cash conversion, working capital,
cost base, operational efficiency, customer/tenant/borrower concentration, management depth,
governance, compliance, systems, contracts, CapEx backlog and transaction readiness.

### External factors
Interest rates, financing availability, sector multiples, M&A activity, credit spreads,
economic growth, inflation, regulation, energy/commodity prices, FX, technology,
geopolitical exposure and buyer-specific strategic demand.

## D. Sector-specific value creation

### Private equity
Organic growth, pricing, margin improvement, procurement, digitalisation, add-on acquisitions,
integration, management professionalisation, cash conversion, leverage reduction and exit positioning.

### Private debt
Borrower revenue/EBITDA, liquidity, cash flow, leverage, covenant headroom, collateral,
refinancing, maturity management, restructuring, recovery and secondary loan saleability.
Lender protections and borrower growth must be assessed separately.

### Real estate
NOI, rent roll, occupancy, WAULT, tenant covenant strength, lease events, capex, energy
performance, refurbishment, development, planning, yield-on-cost, exit yield and financing.

### Infrastructure
Contracted/merchant revenue, concession/PPA terms, capacity, availability, utilisation,
operating costs, lifecycle CapEx, regulatory framework, project debt, DSCR/LLCR and expansion.

## E. Optimisation domains

### Portfolio optimisation
Expected return, covariance, volatility, CVaR, liquidity, concentration, currency, duration,
credit quality, commitments, transaction costs, turnover and mandate restrictions.

### Acquisition optimisation
Target screening, strategic fit, valuation, quality of earnings, synergy potential, funding,
integration complexity, risk-adjusted returns and downside resilience.

### Disposal optimisation
Hold-versus-sell, exit route, buyer universe, sale price range, net proceeds, fees, taxes
where applicable, execution probability, timing, reinvestment alternatives and portfolio impact.

Optimisation outputs must include a baseline, constraints, assumptions, sensitivity analysis
and an explanation of the recommendation. They are decision support, not automated instructions.

## F. Treasury and collateral

Repo and reverse repo records should capture trade dates, start/end cash, rate, day-count
basis, currency, collateral identifiers, market values, haircuts, margin frequency,
substitution rights, settlement status, counterparty and governing agreement.

Collateral workflows should include eligibility rules, valuation source/time, haircut,
concentration limits, margin calls, disputes, substitutions, settlement, encumbrance and
shortfall escalation. Exact calculations must follow transaction documentation and applicable
institutional policy.

## G. Model governance

Every model output should record:
- Run ID and timestamp.
- Data as-of date and source.
- Model and code version.
- Parameter and assumption set.
- Currency and units.
- Validation results and exceptions.
- Reviewer/approval status where applicable.
- Known limitations and intended use.


## H. Interactive dashboard presentation layer (v0.3 prototype)

The Streamlit application under `dashboard/` is the primary user interface
prototype. Its current presentation uses custom HTML and CSS rendered through
Streamlit components. Plotly integration remains a potential enhancement and is
not yet implemented. The interface should call the existing Python calculation
modules rather than reimplement portfolio mathematics inside presentation code.

The dashboard must distinguish:
- calculated outputs supported by the current sample and Python modules;
- user-entered scenario assumptions;
- unavailable metrics for which required source data is not present; and
- roadmap capabilities that have not yet been implemented.

The current synthetic sample contains two instruments and seven observations.
It is not suitable for robust statistical risk estimation. Geographic exposure,
issuer look-through, holdings concentration, liquidity and FX analytics require
additional classified holdings and market data. Fixed-income portfolio
analytics require a reconciled bond-position schedule. The Efficient Frontier
must not be presented as available until the optimisation engine is implemented
and tested.

The Excel/VBA workbook remains a supplementary reporting artefact. It is not
the primary interactive interface.

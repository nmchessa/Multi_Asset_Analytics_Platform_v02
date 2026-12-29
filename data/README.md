# Data directory

This directory separates consolidated portfolio inputs from synthetic validation fixtures.

## portfolio/

Approved v0.3 portfolio inputs consumed by the dashboard data loader:

- `portfolio_instrument_register_v0_3.csv` — instrument identifiers and the Intermediate 25 / Defensive 30 scenario allocations.
- `unified_portfolio_exposure_register_v0_1.csv` — source-dated geography, sector, currency and issuer exposure records.
- `sector_taxonomy_crosswalk_v0_1.csv` — sector taxonomy mapping, including provisional mappings flagged for review.
- `bond_reference_data_v0_6.csv` — bond contractual reference data and evidence notes.

These are versioned source files, not a live market-data feed. Check each record's status, source date, methodology and validation note before using it in a calculation. The dashboard must not infer missing market prices, returns, nominal positions or cash yields.

## sample/

The files in `sample/` are synthetic v0.2 demonstration fixtures used by the R validation workflow and related tests. They are not actual holdings or market observations and must never be used as a substitute for the consolidated €500,000 v0.3 portfolio.

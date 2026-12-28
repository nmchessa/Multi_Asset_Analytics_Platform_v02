# Initial Analytics Methodology — v0.2

## 1. Scope

The v0.2 working prototype covers input validation, simple periodic returns, per-instrument performance metrics, constant-weight portfolio returns, historical portfolio risk summaries, covariance/correlation analysis, volatility and risk attribution, scenario stress testing, and selected fixed-income sensitivity calculations.

The implementation is a research and demonstration prototype. It is not a production risk engine, approved valuation model, regulatory reporting system or investment recommendation tool.

## 2. Data and validation conventions

- Price panels are expected to have a unique, ascending `DatetimeIndex`, unique instrument identifiers, numeric finite values and strictly positive prices.
- Missing prices are not forward-filled by the return calculation.
- Portfolio weights must be numeric, finite, non-negative, uniquely labelled and sum to 1 within the configured tolerance.
- Source, as-of date, currency, units and transformation steps should be recorded with each real dataset.
- Price inputs should be total-return adjusted where appropriate and available. Corporate actions and instrument-specific conventions must be checked.
- The sample files in `data/sample/` are synthetic/illustrative and must not be treated as live market data.

## 3. Return and portfolio conventions

- Simple periodic return: `P_t / P_(t-1) - 1`.
- Portfolio returns apply the specified constant weights to each period's asset returns. This represents periodic rebalancing to target weights, not buy-and-hold weight drift.
- Annualisation uses 252 trading periods per year by default.
- Annualised arithmetic return is the arithmetic mean periodic return multiplied by the annualisation factor. It is not a geometric return forecast.
- Performance and risk metrics are sensitive to sample length, frequency, missing-data treatment and market regime.

## 4. Historical risk metrics

- Historical VaR and Expected Shortfall are empirical one-period estimates based on the observed return sample and selected confidence level.
- Maximum drawdown is calculated from the cumulative wealth path, including the initial wealth point.
- Historical tail estimates require sufficiently long and representative observations. The included demonstration dataset has only seven return observations; VaR and Expected Shortfall from this sample are statistically unreliable.
- A 250-observation threshold is used in the demonstration dashboard as a minimum initial assessment flag, not as a universal regulatory or statistical sufficiency standard. Longer samples and stress/regime analysis may be required.
- The annualised arithmetic return produced from seven illustrative observations is a mathematical annualisation only and must not be described as expected or forecast return.

## 5. Covariance, volatility and risk attribution

- Covariance is annualised using the configured periods-per-year convention.
- Portfolio volatility is calculated from `sqrt(w' Σ w)`.
- Marginal contribution to risk is derived from the covariance matrix and portfolio weights; component contribution is the weight multiplied by marginal contribution.
- Percentage contribution to total risk is component contribution divided by total portfolio volatility. Negative contributions can occur when an asset provides diversification benefits; individual contributions can therefore exceed 100% or be negative while summing to 100%.
- Covariance inputs are checked for symmetry and positive semidefiniteness within numerical tolerance.

## 6. Stress testing

- Scenario shocks are decimal returns (for example, -0.15 represents -15%).
- Portfolio scenario impact is the weighted sum of asset shocks under the specified portfolio weights.
- Stress scenarios are deterministic sensitivities, not probabilistic forecasts. Scenario design, shock calibration, liquidity effects, correlations under stress and second-order effects require further development.

## 7. Fixed-income sensitivity

- Approximate percentage price change: `-Modified Duration × Δy + 0.5 × Convexity × (Δy)^2`.
- Yield changes are expressed as decimals; 100 basis points equals 0.01.
- DV01 is reported as the positive absolute EUR sensitivity to a one-basis-point yield move.
- The combined rate and credit-spread shock example applies a simplified additive shock assumption. It does not use a separately calibrated spread duration, key-rate duration, full yield curve repricing or cash-flow valuation.
- Bond market values, duration, convexity, shock assumptions, currency and conventions must be independently sourced and reviewed.


## 8. Independent Python–R validation

The R script independently calculates selected statistical metrics, including annualised volatility, Pearson correlation and annualised covariance.
The Python reconciliation engine independently calculates the corresponding metrics and compares the results against the R-exported CSV.
The reconciliation process checks metric coverage, asset identifiers, numerical validity and absolute differences against a configurable tolerance.
The v0.2 illustrative dataset produced 10 successful comparisons across volatility, correlation and covariance, all within a tolerance of 1e-8.
This demonstrates numerical agreement for the tested calculations and dataset. It does not establish statistical reliability, validate every model component or constitute independent model approval.

## 9. Known limitations

The v0.2 implementation does not include:
- FX conversion or multi-currency aggregation;
- transaction costs, taxes or portfolio cash-flow modelling;
- bond cash-flow/YTM pricing, accrued interest, key-rate duration or calibrated spread duration;
- liquidity, market impact, collateral, repo or counterparty risk engines;
- derivatives pricing or nonlinear portfolio valuation;
- private-market NAV, capital-account, commitment or deal-level valuation engines;
- acquisition underwriting, portfolio-company value-creation analytics or disposal optimisation;
- production-grade data ingestion, model approval, access control or audit infrastructure.

## 10. Validation principles

Software tests verify implemented behaviour for defined test cases. They do not prove that assumptions are economically appropriate, source data are correct, outputs are statistically reliable or the system is fit for production. Real-world use requires independent data verification, model review, benchmarking, governance and approval.

# Interactive Dashboard — v0.3 preview

The Streamlit dashboard is a consolidated-portfolio interface built around the existing Python portfolio-data engine and the dark navy/teal institutional visual system.

## Workspaces

- Portfolio Overview — scenario allocation, headline portfolio indicators, allocation summaries and reconciliation information.
- Exposure Analytics — geography, sector, currency and issuer exposure with source/classification qualifications.
- Fixed Income — six-bond reference register and contractual information, with valuation limitations disclosed.
- Data Quality — source status, validation notes, coverage and analytical limitations.
- Performance & Risk — explicitly identifies unavailable full-portfolio metrics until complete validated ETF, bond and cash return histories are integrated.

## Run

From the repository root:

```powershell
python -m pip install -r requirements.txt
streamlit run dashboard/app.py
```

This is a research and demonstration preview. It is not a production risk system, investment recommendation engine, or source of investment advice. The dashboard candidate has passed syntax compilation; full runtime and end-to-end validation remain outstanding.

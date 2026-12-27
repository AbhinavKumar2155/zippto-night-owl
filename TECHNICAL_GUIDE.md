# Zippto Night Owl · Technical guide

**The midnight shift lost ₹21.52 per delivered order.** Daytime orders earned ₹97.17. Free night delivery increased orders per assigned customer by 14.86% while reducing variable contribution by ₹12.48 per assigned customer. The CFO memo recommends ending the blanket waiver and testing a smaller service footprint.

[Portfolio landing page](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/) · [Live dashboard](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html) · [Analytical report and SQL answer table](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/analysis.html) · [One-page CFO memo](docs/CFO-memo.pdf) · [Verification and traceability](verification.md)

## Explore

The public dashboard runs on ChatGPT Sites. The repository also contains a runnable Streamlit app. No Power BI report is included.

The dashboard opens on **Night** with matching daytime values under each KPI. Select Hyderabad in the ranked city table to inspect its stores. Switch the weekly chart to contribution per order or on-time performance, then click a week to focus the KPIs and location table. Click that week again to release it. **Clear all filters** returns to all shifts and markets. CSV export includes the counts underlying the selected rates. Open `docs/offline.html` with the other docs files alongside it for offline use.

## Architecture

| Layer | Implementation | Output |
|---|---|---|
| Inputs | [Challenge archive v1.1](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip), 340,249 event rows, customer, store, rider and randomization tables, hourly rider rates and cost sheet | Source CSV and JSON |
| Transform | Python and pandas normalize event times, spelling, grain and refunds, then build a complete store-night calendar | Local SQLite tables and cost ledger |
| Answers | 12 SQLite SELECT statements in `analysis/answers.py` | `docs/answers.csv` with SQL and results |
| Inference | Customer-level aggregates and delta-method intervals in `analysis/experiment.py` | Arm comparisons, balance, weeks, daytime demand and forecast CSVs |
| Presentation | Lightweight browser dashboard and optional Streamlit frontend consume the same precomputed cube | Exact scoped repeat rates, filtered KPIs and store drill-down |

The public dashboard needs only the summary cube. The store and customer joins, distinct buyers and repeat counts are calculated during the build. No per-order files or customer IDs are served. Scope-specific buyer counts prevent double counting when someone orders in several weeks or stores.

## Rebuild from the archive

Use Python 3.12. Extract the archive into a directory named `data` next to this README. The checked-in dashboard also works without a rebuild. From the repository root:

```sh
python -m venv .venv
# Activate .venv in your shell, then:
python -m pip install -r requirements.txt
python analysis/build.py data --db analysis.sqlite
python analysis/publish.py
python tests/verify.py analysis.sqlite data
python tests/source_check.py data
python tests/streamlit_check.py
python -m streamlit run streamlit_app.py
```

For the web version run `python -m http.server 8000 --directory docs` and open localhost on port 8000. To repeat the browser regression and regenerate the PDF, install Playwright for Node (`npm install --no-save playwright`, then `npx playwright install chromium`) and run `node tests/browser.cjs`. Set `CHROME_PATH` to a system Chrome executable if preferred. Review editorial text in `analysis/publish.py` when using a different dataset release.

## Data and method

- The 16-week observation period begins 3 August 2026. Launch is midnight IST on 28 September. The final observed day is 22 November. Convert Z-stamped UTC events before applying local dates or the [00:00, 04:00) night window.
- Link each refund ID ending in `-R` to the original delivery. Net GMV subtracts refunds. The supplied revenue definition is 22% × (GMV − discount) + delivery fee. Hourly rider rates, ₹7 packaging, and ₹2,300 per enabled store-night determine contribution. The full cost bridge is in `docs/economics.csv`.
- Assignment covers all 42,000 customers. An assigned user with zero orders contributes a zero to order frequency, conversion and per-user margin. Ratio estimates and uncertainty use the customer as the independent unit. Details and week-by-week results are in the analytical report.
- The trial addresses the fee waiver. Removing delivery coverage changes service availability, a different intervention. The forecast is an eight-week-history baseline; the report includes rolling-origin forecast errors. Long-term retention and avoidable store cost need follow-up evidence.

## Deployment

The published dashboard serves the files in `docs/`. A public GitHub repository can also serve this directory with GitHub Pages set to the main branch and the /docs folder. For Streamlit Community Cloud, choose the public repository and point the app at `streamlit_app.py` on Python 3.12. The committed cube is sufficient for deployment.

## Walkthrough

1. Show two rows with the same order ID represented by a UTC instant and its IST equivalent. Explain why raw row equality misses duplicates and why refund suffixes must survive deduplication.
2. Walk from a Bengaluru night order's GMV to revenue and variable contribution. Then allocate its store-night cost and show the full calendar reconciliation across 896 store-nights.
3. Compare frequency, conversion, variable contribution and the week-8 gap. A user who ordered ten times remains one randomized unit. Separate the paid-pilot decision from the question of whether to close stores.

**Portfolio description.** Built an auditable SQL and Python analysis of 340k delivery events, evaluated a 42k-customer pricing experiment, and shipped a public dashboard linking operating metrics to a city-level coverage decision.

# Requirement traceability and verification

Tested on Windows, Python 3.12, pandas 3.0.1, NumPy 2.3.5, SQLite, Streamlit 1.69.0 and Chromium. All 12 queries were executed against the built database. The challenge's private answer key was unavailable.

| ID | Original requirement | Implementation and evidence | Testing method | Status |
|---|---|---|---|---|
| M1 | Audit planted data issues, counts and remedies | `analysis/build.py`, `docs/audit.csv`, `docs/city-aliases.csv` | Raw-to-delivered counts, normalized duplicate payloads and dimension integrity assertions | Implemented and Verified |
| M2 | Cost bridge by city and hour band, including idle nights | `docs/economics.csv`, store calendar and ledger | Independently recomputed night CM, compared fixed cost with 16 × 56 × ₹2,300, removed orders to force an idle night | Implemented and Verified |
| M3 | All 12 answers with queries | `analysis/answers.py`, `docs/answers.csv`, report | Re-executed all SQL and compared saved results; supplementary pandas checks on repeat and volume | Implemented and Verified |
| M4 | Randomization, conversion, frequency, AOV, margin, significance, novelty | `analysis/experiment.py`, balance, experiment and weekly CSVs | Checked assignment uniqueness/coverage, group sizes and reported confidence intervals; late vs early tested within user | Implemented and Verified |
| M5 | KPIs, filters, drill-down and export | Public web app in `docs/`; Streamlit app at root | Chromium regression on six KPIs, all filters, city/store drill-down, empty result and CSV download; separate Streamlit AppTest | Implemented and Verified |
| M6 | One-page decision memo, three facts and risks | `docs/CFO-memo.pdf`, `docs/report.html` | PDF page count, visual inspection and reconciliation to analysis | Implemented and Verified |
| M7 | AI assistance, correction and validation | AI judgment in `docs/analysis.html` | First duplicate payload check failed with untrimmed city aliases; same assertion passed after normalization | Implemented and Verified |
| B1 | Daytime orders by night-user status | `docs/daytime.csv` | Aggregated all assigned users, including nonbuyers; groups sum to 42,000 | Implemented and Verified |
| B2 | Four-week demand forecast | `docs/forecast.csv` | Four expanding-history one-step holdouts on weeks 5 to 8; horizon limitation in report | Implemented and Verified |
| B3 | Optional ask-the-data chat | Outside implemented bonuses | No chat interface | Not Implemented |
| D1 | Public GitHub repo created after unlock | Local Git source repository and public-ready contents | Host CLI reported unauthenticated; connected GitHub app lacks repository creation | Partially Implemented |
| D2 | Public report and live dashboard | Public Sites publication, links in README | Deployment service returned successful release with public audience | Implemented and Verified |
| D3 | Deployment on named BI platform | `streamlit_app.py` and tested dependencies | Streamlit local AppTest passed. Public deployment uses the static web dashboard | Partially Implemented |
| P1 | Plan, architecture, maintainability, reproducibility | `docs/roadmap.md`, README, requirements | Executed ingestion, transformation, inference, publication and regression commands | Implemented and Verified |
| P2 | Responsive UI, navigation and states | `docs/app.js`, HTML, CSS | Checked 375, 768, 1280 px horizontal overflow, empty results, navigation and downloads. Network-failure state implemented without fault injection | Partially Implemented |
| P3 | Appropriate backend and analytical model | Python build, SQLite, summary cube and baseline forecast | Database reconciliations and model holdouts | Implemented and Verified |
| P4 | Standalone API, credentials, model tuning | Static public aggregate delivery; parameter-free baseline | No external API or tuned model required for these outcomes | Not Applicable |
| P5 | Test, debug, retest, document; interview guide | `tests/`, README walkthrough and this matrix | Executed data, browser and Streamlit checks | Implemented and Verified |

## Bugs caught during verification

The city normalizer initially left padded lowercase names unresolved. After stripping whitespace before applying the aliases, financial and normalized time payloads agreed for all repeated IDs. The browser test initially failed an exact accessible-name lookup on a filter. Explicit select labels fixed it. The same test then passed through the export and memo steps.

## Scope of verification

The independent source audit in `tests/source_check.py` recomputed the results without importing the production pipeline. It retained the last duplicate, used named-timezone conversion, and assigned cities from the store dimension. All 12 answers matched at the published precision. All 2,349 aggregate rows matched across order count, GMV, contribution, on-time count, distinct buyers and repeat buyers. An independent sample-covariance calculation reproduced the seven randomized contrasts, confidence intervals and p-values.

Dashboard version 2 passed Chromium checks on shift comparison, trend metric selection, week selection and release, city ranking, drill-down, return navigation, filter reset, empty results, mobile overflow and CSV export. The live dashboard uses ChatGPT Sites. Streamlit passed local application tests. No Power BI artifact or Power BI Service deployment is included.

The database is rebuilt locally from the original challenge archive. The idle-night test perturbs a temporary copy of the actual data and preserves the original. The report and published cube use only the unmodified challenge data. QA covers the documented browser workflows and viewport widths. High-concurrency serving, a screen-reader audit, and performance of a production-scale Streamlit deployment were outside these checks.

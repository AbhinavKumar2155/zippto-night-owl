# Zippto Night Owl

**An end-to-end analytics case study measuring whether late-night grocery delivery is economically sustainable.**

[![Live dashboard](https://img.shields.io/badge/Live-Dashboard-111827?style=for-the-badge)](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html)
[![Case study](https://img.shields.io/badge/Explore-Case%20Study-2563eb?style=for-the-badge)](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/)
[![CFO memo](https://img.shields.io/badge/Download-CFO%20Memo-059669?style=for-the-badge)](docs/CFO-memo.pdf)

[Open the live dashboard](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html) | [Read the case study](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/) | [Read the technical guide](TECHNICAL_GUIDE.md)

[![Night Owl dashboard preview](design/dashboard-preview.png)](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html)

## Executive summary

Zippto offered free delivery during overnight hours to test whether it could grow demand in a low-usage period. The analysis found that the waiver increased order frequency, but did not create enough contribution to cover the additional operating costs.

| Metric | Night | Day |
|---|---:|---:|
| Contribution per delivered order | **-₹21.52** | **₹97.17** |
| Effect of free delivery on orders per assigned customer | **+14.86%** | - |
| Variable contribution per assigned customer | **-₹12.48** | - |
| Highest nightly loss by city | **Hyderabad: -₹52.14/order** | - |

**Recommendation:** End the blanket delivery-fee waiver. The store-footprint decision should be tested separately because the experiment randomized the fee, not store operating hours.

## Dashboard

The dashboard provides:

- Filter by city, store, week, hour band, and experiment group
- Compare night and daytime contribution, volume, GMV, and on-time performance
- Review weekly trends and city or store contribution rankings
- Export the underlying records for the current selection
- Use a precomputed, privacy-conscious cube that contains no customer-level identifiers

To begin:

1. Open the [live dashboard](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html).
2. Start with **Night** and select **Hyderabad**.
3. Choose a week to focus the KPIs and location table.
4. Switch to **Contribution / order** to inspect unit economics.
5. Use **Clear all filters** to return to the full view.

## Run locally

### Option 1: Open the offline dashboard

No installation or internet connection is required after download.

1. Download or clone this repository.
2. Keep the files inside `docs/` together.
3. Open `docs/offline.html` in a modern browser.

### Option 2: Run the Streamlit app

**Prerequisite:** Python 3.12

```bash
git clone https://github.com/AbhinavKumar2155/zippto-night-owl.git
cd zippto-night-owl
python3.12 -m venv .venv
```

Activate the environment:

- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Install dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit. Press `Ctrl+C` to stop it.

On Windows, the setup can also be run without activation:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

## Project structure

```text
zippto-night-owl/
├── analysis/            Data cleaning, SQL answers, and experiment analysis
├── design/              Dashboard preview and design exports
├── docs/                Dashboard, case-study pages, reports, and offline build
├── tests/               Data, source, Streamlit, and browser verification
├── streamlit_app.py     Optional interactive Streamlit frontend
├── TECHNICAL_GUIDE.md   Rebuild and deployment documentation
├── verification.md      Verification results and traceability
└── requirements.txt     Python dependencies
```

## Methodology

- Converted UTC timestamps to Indian Standard Time before defining the 00:00–04:00 night window.
- Linked refund records ending in `-R` to their original delivered orders.
- Calculated net GMV, revenue, rider and packaging costs, and overnight store costs.
- Included all enabled store-nights, including nights with zero orders, in store-cost calculations.
- Treated each randomized customer as the independent unit of analysis.
- Included assigned customers with zero orders when estimating frequency, conversion, and contribution per user.
- Used 340,249 source events and 42,000 randomized customers from the supplied challenge archive.

The data scope, SQL definitions, assumptions, and cost bridge are documented in the [technical guide](TECHNICAL_GUIDE.md) and [verification report](verification.md).

## Key findings

- Night orders lost **₹21.52 per delivered order** across four cities.
- Hyderabad had the lowest night contribution at **-₹52.14 per order**.
- Free delivery increased night orders per assigned customer by **14.86%**.
- The additional orders did not offset the waiver: variable contribution fell by **₹12.48 per assigned customer** before overnight store costs.

The full 12-question answer set is available in [docs/answers.csv](docs/answers.csv), with SQL in [analysis/answers.sql](analysis/answers.sql).

## Rebuild the analysis

The checked-in dashboard is ready to use and does not require raw data. To rebuild it from the challenge archive:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python analysis/build.py data --db analysis.sqlite
python analysis/publish.py
python tests/verify.py analysis.sqlite data
python tests/source_check.py data
python tests/streamlit_check.py
python -m streamlit run streamlit_app.py
```

Place the extracted archive in a directory named `data/` beside `streamlit_app.py` before rebuilding.

For browser-regression testing and PDF regeneration:

```bash
npm install --no-save playwright
npx playwright install chromium
node tests/browser.cjs
```

Set `CHROME_PATH` if you want to use an existing Chrome executable instead of Playwright's Chromium build.

## Technology

- Python and pandas for cleaning and analysis
- SQLite and SQL for metric calculations and verification
- Streamlit for the interactive Python dashboard
- HTML, CSS, and JavaScript for the published and offline dashboards
- CSV and JSON for lightweight, auditable published data

## Limitations

- The experiment tested the delivery-fee waiver, not a complete store-hours intervention.
- Store consolidation and long-term retention require separate testing and evidence.
- Forecasting and sensitivity analysis should not be treated as a guarantee of future results.

## Interview walkthrough

> “I built this analysis to determine whether late-night grocery delivery could support itself economically. I normalized timestamps, linked refunds, reconciled source events, and calculated contribution after delivery, packaging, and store costs. I found that free night delivery increased order frequency but reduced variable contribution per assigned customer. I therefore recommended ending the blanket waiver and treating store consolidation as a separate decision.”

Practise follow-ups:

- Why convert timestamps before assigning an hour band?
- Why include customers who were assigned but never placed an order?
- How are refund, rider, packaging, and store costs calculated?
- Why does a fee experiment not establish whether stores should close?

## Documentation

- [Technical guide](TECHNICAL_GUIDE.md)
- [CFO memo](docs/CFO-memo.pdf)
- [Verification report](verification.md)
- [Project roadmap](docs/roadmap.md)
- [Published analysis](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/analysis.html)

## Author

**Abhinav Kumar**

- GitHub: [@AbhinavKumar2155](https://github.com/AbhinavKumar2155)

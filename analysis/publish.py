"""Render portable reports and dashboard from the computed outputs."""
from pathlib import Path
from html import escape
import json
import pandas as pd

SITE = Path(__file__).resolve().parents[1]/"docs"


def page(title, body):
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Zippto</title><link rel="stylesheet" href="style.css">
<style>article{{max-width:960px;margin:auto;padding:24px}}article h1{{font-size:3rem}}article h2{{margin:2rem 0 .5rem}}
pre{{white-space:pre-wrap;background:#edf1e9;padding:12px;font-size:.85rem}}.scroll{{overflow:auto}}
@media print{{header,nav{{display:none}}article{{padding:0}}article h1{{font-size:25pt}}article h2{{margin:10pt 0 3pt}}}}</style>
<header><div class="wrap top">Zippto &nbsp; / &nbsp; Finance analytics<a href="dashboard.html">Dashboard</a></div></header>
<article>{body}</article></html>"""


def table(name):
    frame = pd.read_csv(SITE/(name+".csv"))
    return '<div class="scroll">'+frame.to_html(index=False,border=0,float_format=lambda v:f"{v:.5g}")+'</div>'


def render():
    # Narrative is the editorial interpretation of v1.1; CSV tables are rebuilt on every run.
    memo = """<p class="eyebrow">CFO DECISION MEMO &nbsp; · &nbsp; EIGHT WEEKS TO 22 NOVEMBER 2026</p>
<h1>End the blanket night fee waiver.</h1>
<p>Keep Bengaluru on a measured, paid-delivery pilot. Test consolidating coverage in Gurugram and Hyderabad, and require Mumbai to show a path to store-level break-even before expansion.</p>
<h2>1 &nbsp; Every city lost money overnight</h2>
<p>The 29,343 night deliveries lost ₹6.32 lakh in contribution, or ₹21.52 each. Day orders earned ₹97.17 each.
Night contribution ranged from −₹1.77 per order in Bengaluru to −₹52.14 in Hyderabad. All four cities incurred ₹5.15 lakh in overnight store cost each.</p>
<h2>2 &nbsp; Free delivery bought frequency at a loss</h2>
<p>Waiving the fee raised night orders from 0.650 to 0.747 per assigned user (+14.86%).
Variable contribution fell ₹12.48 per assigned user (95% CI −₹14.16 to −₹10.80), even before allocating overnight store costs.</p>
<h2>3 &nbsp; The early demand advantage faded</h2>
<p>The treatment gap fell from +0.029 night orders per user in week 1 to approximately zero in week 8.
Conversion rose 0.35 percentage points across the full period (95% CI −0.43 to +1.14). The 85.72% repeat rate among night buyers describes an active subset.</p>
<h2>Decision risks</h2><p>The trial randomized the fee. Store closures and lifetime habit formation need separate evidence.
Consolidation saves cash only if shifts can be removed, and longer delivery distances could reduce on-time performance.
Pilot consolidation by store cluster and track paid demand, service, refunds and realized staffing savings.</p>
<nav><a href="analysis.html">Full report, methods and 12 SQL answers ↗</a></nav>"""
    (SITE/"report.html").write_text(page("CFO memo",memo),encoding="utf8")
    body = """<p class="eyebrow">ANALYTICAL REPORT · V1.1</p><h1>Night delivery after eight weeks</h1>
<p>Across four cities, late-night delivery generated demand and lost contribution. The randomized fee waiver increased order frequency and reduced contribution per assigned customer. <a href="report.html">Read the decision memo.</a></p>
<h2>Cleaning ledger</h2><p>Counts refer to the grain in each row. Timestamp and city repairs overlap. After normalization, duplicate ID payloads agree on city, instant, customer, store and monetary fields. Retain observed positive order values, including the ₹1 minimum. Empty promo codes carry no information about the amount discounted.</p>"""+table("audit")
    body += """<h2>Unit economics by city and hour band</h2><p>INR throughout. Revenue = 0.22 × (GMV − discount) + delivery fee, per the supplied cost sheet. Refunds reduce net GMV and enter the refund rate. The sheet’s revenue formula uses original GMV. CM = revenue − hourly rider cost − packaging − fixed store cost. Each of 16 enabled stores incurs ₹2,300 on each of 56 nights. Allocate each active store-night equally across its orders. A vacant night retains its full cost with zero orders in the denominator. The calendar reconciles to ₹20,60,800.</p>"""+table("economics")
    body += """<h2>Fee-waiver experiment</h2><p>All 42,000 assigned customers enter the analysis, including zero-order customers. Control has 20,902 and free delivery has 21,098. Under a 50:50 split, the two-sided normal sample-ratio test gives p≈0.34. Prelaunch order rates and city composition are similar across arms.</p>"""+table("balance")
    body += """<p>Differences are free delivery minus control. Conversion means at least one delivered night order. Frequency is night orders per assigned user. AOV is total night GMV divided by night orders. The ratio comparisons use customer-level delta-method standard errors, with independent arms and approximate two-sided 95% normal intervals. AOV and orders per converter can reflect which customers order. Secondary comparisons are exploratory with nominal p-values.</p>"""+table("experiment")
    body += """<p>Allocated margin conditions on the observed shared store-night costs. Changes in arm demand redistribute the fixed cost. Variable contribution per assigned user gives the fee effect before that allocation. Results assume assignment integrity and limited spillover through shared store capacity.</p><h2>Novelty over time</h2><p>Weekly entries are night orders per assigned customer. The late-versus-early comparison uses each user's average weekly frequency in weeks 5–8 minus weeks 1–4 before comparing arms. The treatment gap shrank 0.0119 orders per user per week (95% CI −0.0159 to −0.0079). This pattern is consistent with novelty decay. The data end after week 8.</p>"""+table("weeks")
    body += """<h2>Daytime demand and forecast</h2><p>Night buyers placed 3.439 daytime orders per customer during launch versus 3.437 for other assigned customers. The cohorts are selected by observed behavior, so this comparison cannot establish incremental daytime demand.</p>"""+table("daytime")+"""<p>Four rolling one-week holdouts (weeks 5–8) compare a last-week forecast with a trailing four-week mean. Mean absolute errors were 55 and 89 orders. The last-week model projects 3,538 overnight orders in each of weeks 9–12 under continued trial conditions. Four validation errors provide limited evidence for a four-week horizon, especially if fees or hours change.</p>"""
    body += """<h2>AI judgment and verification</h2><p>AI drafted the transformation, SQL, and inference code. Its first alias lookup missed trailing whitespace. The duplicate-payload assertion failed. Trimming before alias mapping made equivalent event rows agree; the store dimension independently confirms the final city for every delivery. Raw exact duplicates account for only 1,133 rows, versus 3,702 repeated event IDs. Store-calendar cost and customer-level denominators have separate reconciliation checks.</p>
<h2>Business answers and executable SQL</h2><p>The local SQLite database contains raw events, cleaned orders, the launch view, assignment and the cost ledger. Day starts at 04:00 IST. Each result below comes from the accompanying SELECT statement.</p>"""
    for row in pd.read_csv(SITE/"answers.csv").itertuples():
        body += f"<h3>{row.id}. {escape(row.question)}</h3>"+pd.DataFrame(json.loads(row.result)).to_html(index=False,border=0)+f"<pre>{escape(row.sql)}</pre>"
    (SITE/"analysis.html").write_text(page("Analytical report",body),encoding="utf8")
    template = (SITE/"dashboard.html").read_text(encoding="utf8")
    script = "<script>window.localCube="+(SITE/"cube.json").read_text()+";</script>"
    (SITE/"offline.html").write_text(template.replace('<script src="app.js">',script+'<script src="app.js">'),encoding="utf8")


if __name__=="__main__":
    render()

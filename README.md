# Zippto Night Owl 🦉

**Does delivering groceries after midnight pay for itself?** Across four cities, Zippto lost **₹21.52 per night order**. Daytime orders earned **₹97.17 each**.

[Open the dashboard](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html) · [View the case study](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/) · [Read the one-page CFO memo](docs/CFO-memo.pdf)

## Try it in a minute

[![Night Owl dashboard showing the loss per night order, weekly trend and city comparison](design/dashboard-preview.png)](https://zippto-night-owl-economics.abhinavkrish-6786.chatgpt.site/dashboard.html)

Open the dashboard above, or download the repository ZIP, extract it, and double-click **`docs/offline.html`**. Keep the other files in the same folder. The offline dashboard needs no installation.

Start with **Night**, select **Hyderabad**, and click a week. Watch how contribution per order changes as you narrow the selection. Choose **Clear all filters** to start again.

## What the analysis found

| Question | Finding |
|---|---|
| Where did nights lose the most per order? | Hyderabad, at ₹52.14 per order. |
| Did free delivery increase demand? | Yes. Night orders per assigned user rose by 14.86%. |
| Did the extra orders cover the waiver? | Variable contribution fell by ₹12.48 per assigned user, even before overnight store costs. |

**Decision:** End the blanket fee waiver. Test store consolidation separately because the experiment randomized the fee, not the store hours.

## Run the Python app

Use **Python 3.12**. Open a terminal in the extracted folder containing `streamlit_app.py`. The app comes with the data summaries it needs.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

<details><summary>macOS or Linux commands</summary>

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_app.py
```

</details>

Open the local URL printed in the terminal. Press **Ctrl+C** to stop the app.

## Explain it in an interview

> “I wanted to know whether late-night orders earned enough to keep stores open. I cleaned the orders, converted timestamps to Indian time, and matched refunds to their original orders. Then I compared what each shift earned after delivery, packaging and overnight store costs. Free delivery brought in more orders, but it reduced earnings per assigned customer. That’s why I recommended ending the blanket waiver.”

<details><summary>Three follow-up questions to practise</summary>

- **Why convert time first?** An order stamped 19:00 UTC was placed at 00:30 the next day in India. Using the raw hour would put it in the wrong shift.
- **How did you count store costs?** Each night-enabled store costs ₹2,300 per night, even with zero orders. I included every enabled store and every launch night before calculating the average.
- **Why include people who never ordered?** The fee waiver was assigned to customers. Counting everyone in each assigned group includes its effect on whether someone ordered at all.

</details>

## Explore the work

[12 answers with SQL](docs/answers.csv) · [SQL queries](analysis/answers.sql) · [Cleaning and cost calculations](analysis/build.py) · [Test results](verification.md) · [Rebuild from raw data](TECHNICAL_GUIDE.md)

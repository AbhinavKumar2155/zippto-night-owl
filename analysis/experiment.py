"""Intention-to-treat estimates using independent customer-level influence scores."""
import math

import numpy as np
import pandas as pd


def ratio(frame, numerator, denominator):
    y, x = frame[numerator], frame[denominator]
    estimate = y.sum()/x.sum()
    score = (y-estimate*x)/x.mean()
    return estimate, score.var(ddof=1)/len(frame)


def contrast(frame, label, numerator, denominator="one"):
    c, vc = ratio(frame[frame.arm=="control"],numerator,denominator)
    f, vf = ratio(frame[frame.arm=="free_delivery"],numerator,denominator)
    se = math.sqrt(vc+vf)
    diff = f-c
    return dict(metric=label,control=c,free_delivery=f,difference=diff,
                low95=diff-1.96*se,high95=diff+1.96*se,
                p=math.erfc(abs(diff/se)/math.sqrt(2)) if se else float(diff==0))


def experiment(sales,a,ledger,users,site):
    pop = a.set_index("customer_id").rename(columns={"experiment_group":"arm"}).copy()
    pop["one"] = 1
    night = ledger[(ledger.band=="Night") & (ledger.n==1)]
    sums = night.groupby("customer_id")[["n","gmv","cm","store_cost"]].sum()
    pop = pop.join(sums).fillna(0)
    pop["converted"] = pop.n.gt(0).astype(int)
    # Fixed idle-night charge is deterministic conditional on the realized calendar.
    idle = -ledger.loc[ledger.n==0].groupby("arm").cm.sum()
    pop["variable"] = pop.cm+pop.store_cost
    pop["cm"] -= pop.arm.map(idle).fillna(0)/pop.arm.map(pop.arm.value_counts())
    metrics = [contrast(pop,"Night conversion (fraction)","converted"),
               contrast(pop,"Night orders per assigned user","n"),
               contrast(pop,"Night orders per converter","n","converted"),
               contrast(pop,"Night AOV (INR)","gmv","n"),
               contrast(pop,"Allocated night CM per assigned user (INR)","cm"),
               contrast(pop,"Night variable contribution per user (INR)","variable")]
    pop["pre_orders"] = sales[sales.week<=0].groupby("customer_id").size().reindex(pop.index,fill_value=0)
    pop["city"] = users.set_index("customer_id").city
    balance = [contrast(pop,"Prelaunch deliveries per assigned user","pre_orders")]
    for city in sorted(pop.city.unique()):
        pop["in_city"] = pop.city.eq(city).astype(int)
        balance.append(contrast(pop,city+" share","in_city"))
    pd.DataFrame(balance).to_csv(site/"balance.csv",index=False)
    weeks = []
    for week in range(1,9):
        field = f"week_{week}"
        pop[field] = night[night.week==week].groupby("customer_id").size().reindex(pop.index,fill_value=0)
        weeks.append(contrast(pop,str(week),field))
    pop["change"] = pop[[f"week_{i}" for i in range(5,9)]].mean(axis=1)-pop[[f"week_{i}" for i in range(1,5)]].mean(axis=1)
    metrics.append(contrast(pop,"Late minus early change in weekly frequency","change"))
    pd.DataFrame(metrics).to_csv(site/"experiment.csv",index=False)
    pd.DataFrame(weeks).to_csv(site/"weeks.csv",index=False)
    pop["post_day"] = sales[(sales.week>0)&(sales.band=="Day")].groupby("customer_id").size().reindex(pop.index,fill_value=0)
    pop.groupby("converted").agg(users=("one","sum"),pre_orders=("pre_orders","mean"),
                                post_day=("post_day","mean")).to_csv(site/"daytime.csv")
    totals = night.groupby("week").n.sum()
    # Rolling origin: compare last observed demand and trailing four-week average.
    errors = []
    for end in range(4,8):
        actual = totals.iloc[end]
        errors.append([abs(actual-totals.iloc[end-1]),abs(actual-totals.iloc[end-4:end].mean())])
    mae = np.mean(errors,axis=0)
    choice = int(np.argmin(mae))
    level = [totals.iloc[-1],totals.iloc[-4:].mean()][choice]
    pd.DataFrame({"week":range(9,13),"orders":round(level),"model":["last week","4-week mean"][choice],
                  "last_week_mae":mae[0],"moving_mean_mae":mae[1]}).to_csv(site/"forecast.csv",index=False)

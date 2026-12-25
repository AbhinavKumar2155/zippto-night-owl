"""Check published v1.1 answers and dashboard totals directly against source CSVs."""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1])
docs = Path(__file__).resolve().parents[1] / "docs"
read = lambda name: pd.read_csv(root / (name + ".csv"))
events = read("orders")
assign = read("experiment_assignment").set_index("customer_id").experiment_group
stores = read("stores").set_index("store_id")
unique = events.drop_duplicates("order_id", keep="last").set_index("order_id")
sales = unique[(~unique.is_test) & (unique.status=="DELIVERED")].copy()
utc = sales.source_system.eq("legacy_pos")
sales["time"] = pd.to_datetime(sales.created_at.mask(utc))
sales.loc[utc,"time"] = pd.to_datetime(sales.loc[utc,"created_at"],utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
post = sales[sales.time >= "2026-09-28"].copy()
refund = unique[(~unique.is_test) & (unique.status=="REFUNDED")].gmv
refund.index = refund.index.str.removesuffix("-R")
post["refund"] = -refund.reindex(post.index,fill_value=0)
post["city"] = post.store_id.map(stores.city)
post["band"] = np.where(post.time.dt.hour<4,"Night","Day")
post["week"] = ((post.time-pd.Timestamp("2026-09-28")).dt.days//7+1).astype(str)
post["arm"] = post.customer_id.map(assign)
post["ontime"] = post.delivered_minutes.le(post.promised_minutes)
cost=json.loads((root/"cost_sheet.json").read_text())
rider=post.time.dt.hour.map(read("cost_rider_by_hour").set_index("hour").rider_cost_per_order)
post["cm"] = (post.gmv-post.discount)*cost["gross_margin_on_goods"]+post.delivery_fee-rider-cost["packaging_cost_per_order"]
night=post[post.band=="Night"]
store_days=night.groupby([night.store_id,night.time.dt.date])
assert store_days.ngroups==56*stores.night_enabled.sum()
post.loc[night.index,"cm"] -= cost["night_store_cost_per_store_per_night_inr"]/store_days.gmv.transform("size")
answers=[json.loads(x) for x in pd.read_csv(docs/"answers.csv").result]
def check(i,col,expected,precision):
    assert abs(answers[i-1][0][col]-expected)<=.5*10**(-precision)+1e-8,(i,col,expected)
check(1,"delivered",len(sales),0)
ranking=(post.gmv-post.refund).groupby(post.city).sum().sort_values(ascending=False)
for rank,(city,net) in enumerate(ranking.items(),1):
    result=answers[1][rank-1]
    assert (result["city"],result["rank"])==(city,rank) and abs(result["net_gmv"]-net)<.0051
check(3,"night_pct",100*len(night)/len(post),4)
for i,col,func,tol in [(4,"aov",lambda p:p.gmv.mean(),.0051),(5,"ontime_pct",lambda p:100*p.ontime.mean(),.000051),
                       (6,"cm_per_order",lambda p:p.cm.mean(),.0051),(9,"refund_pct",lambda p:100*p.refund.sum()/p.gmv.sum(),.000051)]:
    for item in answers[i-1]:
        assert abs(item[col]-func(post[post.band==item["band"]]))<tol
minimum=post[post.band=="Night"].groupby("city").cm.mean().sort_values()
assert answers[6][0]["city"]==minimum.index[0]
check(7,"cm_per_order",minimum.iloc[0],2)
check(8,"repeat_pct",night.customer_id.value_counts().ge(2).mean()*100,4)
check(10,"duplicates",len(events)-len(unique),0)
check(11,"utc_rows",events.source_system.eq("legacy_pos").sum(),0)
rates=night.arm.value_counts()/assign.value_counts()
for arm in rates.index:
    check(12,arm,rates[arm],6)
check(12,"lift_pct",100*(rates.free_delivery/rates.control-1),4)

# Validate all customer and monetary aggregates used in the interactive controls.
dims=["city","store_id","week","band","arm"]
cube={tuple(r[:5]):r[5:] for r in json.loads((docs/"cube.json").read_text())}
post["total"]="*"
checked=set()
for n in range(6):
    for subset in itertools.combinations(dims,n):
        if "store_id" in subset and "city" not in subset:
            continue
        for labels,frame in post.groupby(list(subset) or ["total"]):
            scope=dict(zip(subset,labels))
            key=tuple(scope.get(d,"*") for d in dims)
            counts=frame.customer_id.value_counts()
            expected=[len(frame),frame.gmv.sum(),frame.cm.sum(),frame.ontime.sum(),len(counts),counts.ge(2).sum()]
            np.testing.assert_allclose(cube[key],expected,atol=.000051,rtol=0)
            checked.add(key)
assert checked==set(cube)
print(f"PASS: 12 independent answers and all {len(checked)} dashboard scopes across six source aggregates.")

# Independently evaluate the reported delta-method intervals from the sample
# covariance of user-level numerators and denominators in each randomized arm.
night = post[post.band=="Night"].copy()
per_store_night = night.groupby([night.store_id,night.time.dt.date]).gmv.transform("size")
night["variable"] = night.cm + cost["night_store_cost_per_store_per_night_inr"]/per_store_night
night["late_minus_early"] = np.where(night.week.astype(int)>4,.25,-.25)
users = night.groupby("customer_id").agg(n=("gmv","size"),gmv=("gmv","sum"),variable=("variable","sum"),
                                        cm=("cm","sum"),change=("late_minus_early","sum")).reindex(assign.index,fill_value=0)
users["one"] = 1
users["converter"] = users.n.gt(0).astype(int)
definitions = [("converter","one"),("n","one"),("n","converter"),("gmv","n"),("cm","one"),("variable","one"),("change","one")]
for row,(y,x) in zip(pd.read_csv(docs/"experiment.csv").itertuples(),definitions,strict=True):
    variances=[]
    for arm in ["control","free_delivery"]:
        group=users[assign.eq(arm)]
        ratio=group[y].mean()/group[x].mean()
        np.testing.assert_allclose(ratio,getattr(row,arm))
        variance=group[y].var()+ratio**2*group[x].var()-2*ratio*group[y].cov(group[x])
        variances.append(variance/(len(group)*group[x].mean()**2))
    se=math.sqrt(sum(variances))
    effect=row.free_delivery-row.control
    np.testing.assert_allclose([row.difference,row.low95,row.high95,row.p],
                               [effect,effect-1.96*se,effect+1.96*se,math.erfc(abs(effect/se)/math.sqrt(2))],
                               rtol=1e-8,atol=1e-13)
print("PASS: all seven randomized contrasts, confidence intervals and nominal p-values")

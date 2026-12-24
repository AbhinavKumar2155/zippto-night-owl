"""Build the analytical ledger, answer table and public aggregate data."""
import argparse
import itertools
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from answers import QUERIES
from experiment import experiment

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
LAUNCH = pd.Timestamp("2026-09-28")
END = LAUNCH + pd.Timedelta(weeks=8)
ALIASES = {"BLR":"Bengaluru","Bangalore":"Bengaluru","bengaluru":"Bengaluru",
           "Bombay":"Mumbai","mumbai":"Mumbai","Gurgaon":"Gurugram","gurugram":"Gurugram",
           "Hyd":"Hyderabad","hyderabad":"Hyderabad"}


def clean(folder):
    read = lambda name: pd.read_csv(folder / (name + ".csv"))
    raw, stores, users, riders, assignment, hourly = map(read, [
        "orders","stores","customers","riders","experiment_assignment","cost_rider_by_hour"])
    cost = json.loads((folder / "cost_sheet.json").read_text())
    assert stores.store_id.is_unique and users.customer_id.is_unique and riders.rider_id.is_unique
    assert assignment.customer_id.is_unique and set(users.customer_id)==set(assignment.customer_id)
    assert hourly.hour.is_unique and set(hourly.hour)==set(range(24))
    o = raw.copy()
    utc = o.created_at.str.endswith("Z")
    assert (utc == o.source_system.eq("legacy_pos")).all()
    local = pd.to_datetime(o.created_at, format="mixed", utc=True).dt.tz_localize(None)
    o["local"] = local + pd.to_timedelta(utc.astype(int)*330, unit="m")
    o["city"] = o.city.str.strip().replace(ALIASES)
    assert len(o.drop(columns=["created_at","source_system"]).drop_duplicates())==o.order_id.nunique()
    unique = o.drop_duplicates("order_id")
    actual = unique.loc[~unique.is_test]
    sales = actual.loc[actual.status=="DELIVERED"].copy()
    refunds = actual.loc[actual.status=="REFUNDED"].copy()
    parents = refunds.order_id.str.removesuffix("-R")
    assert parents.isin(sales.order_id).all() and (refunds.gmv<0).all()
    sales["refund"] = sales.order_id.map(pd.Series(-refunds.gmv.values,index=parents)).fillna(0)
    assert (sales.gmv>=sales.refund).all() and sales.delivered_minutes.notna().all()
    assert sales.city.eq(sales.store_id.map(stores.set_index("store_id").city)).all()
    assert sales.customer_id.isin(users.customer_id).all() and sales.rider_id.isin(riders.rider_id).all()
    sales["hour"] = sales.local.dt.hour
    sales["band"] = np.where(sales.hour<4,"Night","Day")
    sales["date"] = sales.local.dt.normalize()
    sales["week"] = ((sales.date-LAUNCH).dt.days//7)+1
    sales["arm"] = sales.customer_id.map(assignment.set_index("customer_id").experiment_group)
    sales["ontime"] = (sales.delivered_minutes<=sales.promised_minutes).astype(int)
    sales["revenue"] = cost["gross_margin_on_goods"]*(sales.gmv-sales.discount)+sales.delivery_fee
    sales["rider"] = sales.hour.map(hourly.set_index("hour").rider_cost_per_order)
    sales["pack"] = cost["packaging_cost_per_order"]
    post = sales[sales.week>0].copy()
    assert post.week.max()==8 and post.date.max()==END-pd.Timedelta(days=1)
    enabled = stores[stores.night_enabled]
    calendar = enabled.merge(pd.DataFrame({"date":pd.date_range(LAUNCH,periods=56)}),how="cross")
    night = post[post.band=="Night"]
    idx = ["store_id","date"]
    assert night.store_id.isin(enabled.store_id).all()
    calendar = calendar.merge(night.groupby(idx).size().rename("orders"),on=idx,how="left")
    fixed = cost["night_store_cost_per_store_per_night_inr"]
    post = post.merge(calendar[idx+["orders"]],on=idx,how="left",validate="many_to_one")
    post["store_cost"] = np.where(post.band=="Night",fixed/post.orders,0)
    post["cm"] = post.revenue-post.rider-post.pack-post.store_cost
    post["n"] = 1
    idle = calendar[calendar.orders.isna()].copy()
    idle["week"] = (idle.date-LAUNCH).dt.days//7+1
    idle["band"] = "Night"
    # Empty nights have no orders to charge. Split equally by randomized policy arm.
    extras = idle.merge(pd.DataFrame({"arm":sorted(assignment.experiment_group.unique())}),how="cross")
    extras["store_cost"] = fixed/2
    extras["cm"] = -extras.store_cost
    ledger = pd.concat([post,extras],ignore_index=True)
    amounts = ["n","gmv","refund","discount","delivery_fee","ontime","cm","revenue","rider","pack","store_cost"]
    ledger[amounts] = ledger[amounts].fillna(0)
    assert np.isclose(ledger.store_cost.sum(),len(calendar)*fixed)
    assert np.isclose(ledger.cm.sum(),(ledger.revenue-ledger.rider-ledger.pack-ledger.store_cost).sum())
    audit = [
      ("Raw event rows",len(raw),len(raw),"Keep an immutable source file."),
      ("UTC timestamps",int(utc.sum()),0,"Convert Z to IST (+330 minutes); preserve local app timestamps."),
      ("UTC rows changing night/day label",int(((local.dt.hour<4)!=(o.local.dt.hour<4)).sum()),0,"Classify after normalization."),
      ("Noncanonical city strings",int((raw.city!=o.city).sum()),0,"Map spelling/case aliases; check against store city."),
      ("Duplicate event IDs",len(raw)-len(unique),0,f"Normalize first; equivalent event payloads collapse to {len(unique):,} events."),
      ("Test events after deduplication",int(unique.is_test.sum()),0,f"Exclude flagged events; {len(actual):,} production events remain."),
      ("Cancelled production events",int(actual.status.eq("CANCELLED").sum()),0,"Exclude from delivered orders."),
      ("Production refund events",len(refunds),0,"Strip -R and attach the positive refund amount to its original delivery."),
      ("Missing elapsed minutes (raw)",int(raw.delivered_minutes.isna().sum()),0,"Cancelled/refund events lack elapsed time; every retained delivery has a value."),
      ("Blank promo codes (raw)",int(raw.promo_code.isna().sum()),int(sales.promo_code.isna().sum()),"Optional field; use monetary discount as supplied."),
      ("Delivered orders",len(raw),len(sales),"After all filters; one row per order."),
      ("Zero-order enabled store-nights",len(idle),len(idle),"Retain the full overnight cost in the ledger.")
    ]
    quality = pd.DataFrame(audit,columns=["issue","before","after","action"])
    quality.to_csv(SITE/"audit.csv",index=False)
    raw.city.value_counts().rename_axis("raw_city").reset_index(name="rows").assign(
        canonical=lambda x:x.raw_city.str.strip().replace(ALIASES)).to_csv(SITE/"city-aliases.csv",index=False)
    return raw, sales, assignment, ledger, users, calendar


def cube(ledger):
    keys = ["city","store_id","week","band","arm"]
    rows = []
    for size in range(len(keys)+1):
        for dims in itertools.combinations(keys,size):
            if "store_id" in dims and "city" not in dims:
                continue
            group = list(dims) or ["all_rows"]
            frame = ledger if dims else ledger.assign(all_rows="*")
            sums = frame.groupby(group)[["n","gmv","cm","ontime"]].sum()
            counts = frame.groupby(group+["customer_id"]).size()
            sums["buyers"] = counts.groupby(level=list(range(len(group)))).size()
            sums["repeat"] = counts.ge(2).groupby(level=list(range(len(group)))).sum()
            for record in sums.fillna(0).reset_index().to_dict("records"):
                rows.append([*[str(record.get(k,"*")) for k in keys],
                             *[round(record[k],4) for k in ["n","gmv","cm","ontime","buyers","repeat"]]])
    (SITE/"cube.json").write_text(json.dumps(rows,separators=(",",":")),encoding="utf8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data",type=Path)
    parser.add_argument("--db",type=Path,required=True)
    args = parser.parse_args()
    raw,sales,a,ledger,users,calendar = clean(args.data)
    with sqlite3.connect(args.db) as db:
        for name,frame in [("raw",raw),("orders",sales),("assignment",a),("ledger",ledger)]:
            frame.to_sql(name,db,index=False,if_exists="replace",chunksize=5000)
        db.execute("CREATE VIEW IF NOT EXISTS post AS SELECT * FROM orders WHERE week>=1")
        answers = []
        for i,(title,sql) in enumerate(QUERIES,1):
            records = pd.read_sql_query(sql,db).to_dict("records")
            answers.append([i,title,json.dumps(records,ensure_ascii=False),sql])
            print(i,records,flush=True)
        pd.DataFrame(answers,columns=["id","question","result","sql"]).to_csv(SITE/"answers.csv",index=False)
        sql_file = ROOT / "analysis" / "answers.sql"
        sql_file.write_text("\n\n".join(f"-- Q{i}. {title}\n{sql};" for i,title,_,sql in answers)+"\n",encoding="utf8")
    cols = ["n","gmv","refund","discount","delivery_fee","revenue","rider","pack","store_cost","cm"]
    econ = ledger.groupby(["city","band"])[cols].sum()
    econ["cm_per_order"] = econ.cm/econ.n
    econ.round(4).to_csv(SITE/"economics.csv")
    experiment(sales,a,ledger,users,SITE)
    cube(ledger)


if __name__=="__main__":
    main()

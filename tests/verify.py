"""Integration checks on a built v1.1 database plus a vacant-night regression."""
import argparse
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile

import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"analysis"))
import build

p=argparse.ArgumentParser()
p.add_argument("db")
p.add_argument("data",type=Path)
args=p.parse_args()
with sqlite3.connect(args.db) as db:
    post=pd.read_sql_query("SELECT * FROM post",db)
    raw=pd.read_sql_query("SELECT * FROM raw",db)
    assert len(raw)==340249 and raw.order_id.nunique()==336547
    assert post.order_id.is_unique and len(post)==173726
    assert post.loc[post.hour==4,"band"].eq("Day").all()
    assert post.loc[post.hour==0,"band"].eq("Night").all()
    night=post[post.hour<4]
    assert len(night)==29343
    store=16*56*2300
    independent=(.22*(night.gmv-night.discount).sum()+night.delivery_fee.sum()
                 -night.rider.sum()-7*len(night)-store)/len(night)
    assert round(independent,2)==-21.52
    assert round(night.groupby("customer_id").size().ge(2).mean()*100,4)==85.7159
    snapshot=pd.read_csv(build.SITE/"answers.csv")
    for row in snapshot.itertuples():
        assert pd.read_sql_query(row.sql,db).to_dict("records")==json.loads(row.result)
    scope=post[(post.city=="Hyderabad")&(post.band=="Night")&(post.week==1)&
               (post.arm=="control")&(post.store_id=="SHYD00")]
    cube=json.loads((build.SITE/"cube.json").read_text())
    record=next(r for r in cube if r[:5]==["Hyderabad","SHYD00","1","Night","control"])
    assert record[5]==len(scope) and record[-1]==scope.groupby("customer_id").size().ge(2).sum()
    print("PASS: reconciliation, half-open boundary, full-period costs, all answer queries, filtered cube")
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for path in args.data.iterdir():
        if path.name!="orders.csv" and path.is_file(): shutil.copy2(path,root)
    keys=set(night.loc[(night.store_id=="SHYD00")&(night.date==night.date.min()),"order_id"])
    assert keys
    raw=raw[~raw.order_id.str.removesuffix("-R").isin(keys)].copy()
    raw["is_test"]=raw.is_test.astype(bool)
    raw.to_csv(root/"orders.csv",index=False)
    build.SITE=root
    _,_,_,ledger,_,calendar=build.clean(root)
    empty=ledger[ledger.n==0]
    assert len(empty)==2 and empty.cm.sum()==-2300
    assert np.isclose(ledger.store_cost.sum(),store)
    print("PASS: removed all deliveries from one store-night; 2,300 INR retained in full")

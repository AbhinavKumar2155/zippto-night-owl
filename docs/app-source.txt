"""Streamlit entry point using the independently verified operating aggregates."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

DOCS = Path(__file__).parent / "docs"
DIMS = ["City","Store","Week","Hour band","Experiment group"]
SUMS = ["Orders","GMV","Contribution","On time","Buyers","Repeat buyers"]
st.set_page_config(page_title="Zippto Night Owl",layout="wide")


@st.cache_data
def load():
    return pd.DataFrame(json.loads((DOCS/"cube.json").read_text()),columns=DIMS+SUMS)


df=load()
st.caption("ZIPPTO   /   FINANCE ANALYTICS")
st.title("Night Owl economics")
st.write("Delivered orders · 28 September to 22 November 2026 · INR")
filters={}
for dim in DIMS:
    pool=df if dim!="Store" else df[df.City==filters["City"]]
    options=sorted(set(pool[dim])-{"*"})
    filters[dim]=st.sidebar.selectbox(dim,["*"]+options,
        format_func=lambda v:"All" if v=="*" else v.replace("_"," "),
        disabled=dim=="Store" and filters["City"]=="*")


def select(values):
    mask=pd.Series(True,index=df.index)
    for field,value in values.items():
        mask &= df[field].eq(value)
    return df[mask]


selection=select(filters)
if selection.empty or selection.iloc[0]["Orders"]==0:
    st.info("No delivered orders match these filters.")
else:
    row=selection.iloc[0]
    n=row["Orders"]
    metrics=[("Orders",f"{n:,.0f}"),("GMV",f"₹{row['GMV']:,.0f}"),
             ("AOV",f"₹{row['GMV']/n:,.2f}"),("Contribution / order",f"₹{row['Contribution']/n:,.2f}"),
             ("Repeat buyers",f"{row['Repeat buyers']/row['Buyers']:.1%}"),
             ("On time",f"{row['On time']/n:.1%}")]
    for offset in [0,3]:
        for col,(name,value) in zip(st.columns(3),metrics[offset:offset+3]):
            col.metric(name,value)
    weekly=select({k:v for k,v in filters.items() if k!="Week"}).copy()
    weekly=weekly[weekly.Week!="*"] if filters["Week"]=="*" else weekly[weekly.Week==filters["Week"]]
    st.subheader("Weekly trend")
    metric=st.radio("Trend metric",["Orders","Contribution / order","On-time %"],horizontal=True)
    weekly["Contribution / order"]=weekly.Contribution.div(weekly.Orders.where(weekly.Orders.gt(0)))
    weekly["On-time %"]=100*weekly["On time"].div(weekly.Orders.where(weekly.Orders.gt(0)))
    st.bar_chart(weekly.set_index("Week")[metric])
    detail="City" if filters["City"]=="*" else "Store"
    drill=select({k:v for k,v in filters.items() if k!=detail})
    drill=drill[drill[detail]!="*"] if filters[detail]=="*" else drill[drill[detail]==filters[detail]]
    st.subheader(detail+" contribution")
    drill=drill.assign(cm_per_order=drill.Contribution.div(drill.Orders.where(drill.Orders.gt(0))))
    st.dataframe(drill.sort_values("cm_per_order")[[detail,"Orders","GMV","Contribution","cm_per_order"]],
                 column_config={"cm_per_order":st.column_config.NumberColumn("Contribution / order",format="₹%.2f")},hide_index=True)
    st.download_button("Export selection",selection.to_csv(index=False),"night-owl-selection.csv","text/csv")
st.caption("Night covers 00:00–03:59 IST. Repeat buyers placed two or more orders within the selected scope.")

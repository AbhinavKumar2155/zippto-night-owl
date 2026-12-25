"use strict";
const fields = ["City","Store","Week","Hour band","Experiment group"];
const key = values => values.join("|");
const format = (value, digits=0) => value == null || !Number.isFinite(value) ? "—" :
  value.toLocaleString("en-IN",{minimumFractionDigits:digits,maximumFractionDigits:digits});
const division = (x,y) => y ? x/y : null;
async function start(){
  const rows = window.localCube || await fetch("cube.json").then(response=>{
    if(!response.ok) throw Error("Could not load aggregates");
    return response.json();
  });
  const index = new Map(rows.map(row=>[key(row.slice(0,5)),row.slice(5)]));
  const values = ["*","*","*","Night","*"];
  const options = i => [...new Set(rows.filter(r=>i!==1 || r[0]===values[0]).map(r=>r[i]))]
    .filter(v=>v!=="*").sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
  const query = (filters=values)=>index.get(key(filters)) || [0,0,0,0,0,0];
  function change(i,v){values[i]=v;if(i===0)values[1]="*";render();}
  const reset=document.querySelector("#reset");
  reset.onclick=()=>{values.fill("*");render()};
  const measure=document.querySelector("#measure");
  measure.onchange=()=>render();
  const shiftButtons=[["*","All shifts"],["Night","Night"],["Day","Day"]].map(([value,label])=>{
    const button=document.createElement("button");
    button.textContent=label;button.onclick=()=>change(3,value);
    document.querySelector("#shifts").append(button);
    return [button,value];
  });
  function weeklyChart(){
    const metric=measure.value;
    const points=options(2).map(week=>{
      const scope=values.slice();scope[2]=week;
      const [n,,cm,t]=query(scope);
      return [week,metric==="volume"?n:division(metric==="margin"?cm:100*t,n)];
    });
    const numbers=points.map(([,v])=>v??0);
    const low=Math.min(0,...numbers),high=Math.max(0,...numbers),range=high-low||1;
    const zero=-low/range*100,trend=document.querySelector("#trend");
    trend.replaceChildren();
    for(const [week,v] of points){
      const bar=document.createElement("button");
      bar.className="weekrow";bar.setAttribute("aria-pressed",String(values[2]===week));
      const display=v==null?"—":metric==="volume"?format(v):metric==="margin"?"₹"+format(v,2):format(v,1)+"%";
      bar.setAttribute("aria-label","Week "+week+", "+measure.selectedOptions[0].text+" "+display);
      const size=Math.abs(v??0)/range*100;
      bar.innerHTML='<span>Wk '+week+'</span><span class="track"><i></i><b></b></span><span>'+display+'</span>';
      const fill=bar.querySelector("i");fill.style.width=size+"%";fill.style.left=(v<0?zero-size:zero)+"%";
      fill.classList.toggle("negative",v<0);bar.querySelector("b").style.left=zero+"%";
      bar.onclick=()=>{change(2,values[2]===week?"*":week);trend.children[Number(week)-1].focus()};
      trend.append(bar);
    }
  }
  function render(){
    for(const [button,value] of shiftButtons)button.setAttribute("aria-pressed",String(value===values[3]));
    reset.disabled=values.every(v=>v==="*");
    const filters=document.querySelector("#filters");
    filters.replaceChildren();
    fields.forEach((name,i)=>{
      const label=document.createElement("label"), select=document.createElement("select");
      select.setAttribute("aria-label",name);
      label.append(name,select);
      select.add(new Option(i===1 && values[0]==="*"?"Choose a city first":"All","*"));
      options(i).forEach(v=>select.add(new Option(v.replaceAll("_"," "),v)));
      select.value=values[i];select.disabled=i===1 && values[0]==="*";
      select.onchange=()=>{change(i,select.value);filters.querySelectorAll("select")[i].focus()};
      filters.append(label);
    });
    const [n,g,cm,t,b,r]=query();
    const metrics=[["Delivered orders",format(n)],["GMV", "₹"+format(g)],["AOV",n?"₹"+format(g/n,2):"—"],
      ["Contribution / order",n?"₹"+format(cm/n,2):"—"],["Repeat buyers",b?format(100*r/b,1)+"%":"—"],
      ["On time",n?format(100*t/n,1)+"%":"—"]];
    const scopeText=values.map((v,i)=>v==="*"?null:i===2?"Week "+v:v.replaceAll("_"," ")).filter(Boolean).join(" · ");
    document.querySelector("#status").textContent=n?scopeText||"All launch markets · 8 weeks":"No delivered orders match this selection.";
    document.querySelector("#kpis").innerHTML=metrics.map(([label,value],i)=>`<div class="kpi"><span>${label}</span><strong class="${i===3&&cm<0?"loss":""}">${value}</strong></div>`).join("");
    if(values[3]!=="*"){
      const other=values.slice();other[3]=values[3]==="Night"?"Day":"Night";
      const [on,og,oc,ot,ob,or]=query(other);
      const compared=[format(on),"₹"+format(og),on?"₹"+format(og/on,2):"—",on?"₹"+format(oc/on,2):"—",ob?format(100*or/ob,1)+"%":"—",on?format(100*ot/on,1)+"%":"—"];
      document.querySelectorAll(".kpi").forEach((card,i)=>{
        const caption=document.createElement("small");caption.textContent=other[3]+" · "+compared[i];card.append(caption);
      });
    }
    const lead=document.querySelectorAll(".kpi")[3];
    const verdict=document.createElement("em");
    verdict.textContent=n?(cm<0?"Below break-even":cm>0?"Above break-even":"At break-even"):"No deliveries";
    lead.append(verdict);
    const breakdown=i=>(values[i]==="*"?options(i):[values[i]]).map(v=>{
      const f=values.slice();f[i]=v;return [v,query(f)];
    });
    weeklyChart();
    const i=values[0]==="*"?0:1;
    document.querySelector("#breaktitle").textContent=i?"Store contribution":"City contribution";
    const table=document.createElement("table");
    table.innerHTML="<thead><tr><th>Location</th><th>Orders</th><th>CM / order</th></tr></thead>";
    const body=table.createTBody();
    const back=document.querySelector("#back");
    back.hidden=i===0;back.textContent=values[1]==="*"?"All cities":"All stores";
    back.onclick=()=>change(values[1]==="*"?0:1,"*");
    const ordered=breakdown(i).sort(([,a],[,b])=>(division(a[2],a[0])??Infinity)-(division(b[2],b[0])??Infinity));
    for(const [v,a] of ordered){
      const tr=body.insertRow(),cell=tr.insertCell();
      if(values[i]===v)cell.textContent=v;
      else{const btn=document.createElement("button");btn.textContent=v;btn.onclick=()=>change(i,v);cell.append(btn)}
      tr.insertCell().textContent=format(a[0]);
      const amount=tr.insertCell();amount.textContent=a[0]?"₹"+format(division(a[2],a[0]),2):"—";
      if(a[0])amount.className=a[2]<0?"loss":"positive";
    }
    document.querySelector("#detail").replaceChildren(table);
    const exp=document.querySelector("#export");exp.disabled=false;
    exp.onclick=()=>{
      const csv=[fields.concat(["orders","gmv","contribution","on_time_orders","buyers","repeat_buyers"]).join(","),values.concat(query()).join(",")].join("\n");
      const url=URL.createObjectURL(new Blob([csv],{type:"text/csv"})),link=document.createElement("a");
      link.href=url;link.download="night-owl-selection.csv";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    };
  }
  render();
}
start().catch(()=>{document.querySelector("#status").textContent="Aggregate data could not load. Check the connection and reload."});

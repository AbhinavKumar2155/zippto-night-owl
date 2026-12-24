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
  const values = Array(5).fill("*");
  const options = i => [...new Set(rows.filter(r=>i!==1 || r[0]===values[0]).map(r=>r[i]))]
    .filter(v=>v!=="*").sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
  const query = (filters=values)=>index.get(key(filters)) || [0,0,0,0,0,0];
  function change(i,v){values[i]=v;if(i===0)values[1]="*";render();}
  function render(){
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
    document.querySelector("#status").textContent=n?values.filter(v=>v!=="*").join("  ·  ").replaceAll("_"," ")||"All launch markets · 8 weeks":"No delivered orders match this selection.";
    document.querySelector("#kpis").innerHTML=metrics.map(([label,value],i)=>`<div class="kpi"><span>${label}</span><strong class="${i===3&&cm<0?"loss":""}">${value}</strong></div>`).join("");
    const breakdown=i=>(values[i]==="*"?options(i):[values[i]]).map(v=>{
      const f=values.slice();f[i]=v;return [v,query(f)];
    });
    const weekly=breakdown(2),peak=Math.max(1,...weekly.map(([,a])=>a[0]));
    document.querySelector("#trend").innerHTML=weekly.map(([w,a])=>`<div class="bar"><span>Wk ${w}</span><i style="width:${100*a[0]/peak}%"></i><span>${format(a[0])}</span></div>`).join("");
    const i=values[0]==="*"?0:1;
    document.querySelector("#breaktitle").textContent=i?"Store contribution":"City contribution";
    const table=document.createElement("table");
    table.innerHTML="<thead><tr><th>Location</th><th>Orders</th><th>CM / order</th></tr></thead>";
    const body=table.createTBody();
    for(const [v,a] of breakdown(i)){
      const tr=body.insertRow(),cell=tr.insertCell();
      if(values[i]===v)cell.textContent=v;
      else{const btn=document.createElement("button");btn.textContent=v;btn.onclick=()=>change(i,v);cell.append(btn)}
      tr.insertCell().textContent=format(a[0]);tr.insertCell().textContent=a[0]?"₹"+format(division(a[2],a[0]),2):"—";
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

"use strict";
const data=window.EDUCATION_DATA || [];
const $=id=>document.getElementById(id);
const fmt=n=>Intl.NumberFormat("pt-BR").format(n);
const money=n=>Intl.NumberFormat("pt-BR",{style:"currency",currency:"BRL"}).format(n/100);
const pct=(a,b)=>b?Intl.NumberFormat("pt-BR",{style:"percent",minimumFractionDigits:1,maximumFractionDigits:1}).format(a/b):"—";
const months=["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"];
const fields=["campus","course","channel","month"];
const keys=["applications","enrollments","dropouts","active","billed_cents","paid_cents","outstanding_cents"];
function sum(rows){return rows.reduce((a,r)=>{keys.forEach(k=>a[k]+=r[k]);return a},Object.fromEntries(keys.map(k=>[k,0])));}
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}
function group(rows,key){const groups=new Map();rows.forEach(r=>{if(!groups.has(r[key]))groups.set(r[key],[]);groups.get(r[key]).push(r)});return Array.from(groups,([k,v])=>[k,sum(v)]);}
function options(){fields.forEach(k=>{const s=$(k);s.append(el("option",null,"Todos"));s.options[0].value="";let values=[...new Set(data.map(r=>r[k]))];values.sort(k==="month"?(a,b)=>a-b:(a,b)=>a.localeCompare(b,"pt-BR"));values.forEach(v=>{const o=el("option",null,k==="month"?months[v-1]:v);o.value=String(v);s.append(o)});s.addEventListener("change",render)});}
function bars(id,rows,format=fmt,maximum=null){
 const parent=$(id);parent.replaceChildren();
 const max=maximum===null?Math.max(1,...rows.map(r=>r[1])):maximum;
 rows.forEach(([label,value,color,display])=>{const bar=el("div","bar");bar.append(el("span","bar-label",label));const track=el("div","track");const fill=el("span","fill "+(color||""));fill.style.width=Math.min(100,Math.max(0,100*value/max))+"%";track.append(fill);bar.append(track,el("span","bar-value",display??format(value)));parent.append(bar)});
}
function render(){
 const rows=data.filter(r=>fields.every(k=>!$(k).value||String(r[k])===$(k).value));
 const t=sum(rows);$("status").textContent=fmt(t.applications)+" inscrições no recorte selecionado";
 const metrics=[["Inscrições",fmt(t.applications),"Coorte de captação"],["Matrículas",fmt(t.enrollments),"Ativos + evadidos"],["Conversão",pct(t.enrollments,t.applications),"Matrículas / inscrições"],["Evasão",pct(t.dropouts,t.enrollments),"Evadidos / matriculados"],["Alunos ativos",fmt(t.active),"Situação no cenário simulado"],["Faturado",money(t.billed_cents),"Valor simulado por coorte"],["Recebido",money(t.paid_cents),"Pagamentos simulados"],["Saldo a receber",money(t.outstanding_cents),pct(t.outstanding_cents,t.billed_cents)+" do faturado"]];
 $("metrics").replaceChildren(...metrics.map(([label,value,help])=>{const card=el("article","metric");card.append(el("span",null,label),el("strong",null,value),el("small",null,help));return card}));
 bars("funnel",[["Inscrições",t.applications],["Matrículas",t.enrollments,"teal"],["Ativos",t.active,"gold"]]);
 const monthly=new Map(group(rows,"month"));bars("months",months.map((n,i)=>[n,monthly.get(i+1)?.enrollments||0,"teal"]));
 bars("courses",group(rows,"course").sort((a,b)=>b[1].enrollments-a[1].enrollments).map(([k,v])=>[k,v.applications?v.enrollments/v.applications:0,"teal",pct(v.enrollments,v.applications)]),fmt,1);
 bars("financial",[["Faturado",t.billed_cents],["Recebido",t.paid_cents,"teal"],["Saldo",t.outstanding_cents,"gold"]],money);
 const body=$("table");body.replaceChildren();group(rows,"campus").sort((a,b)=>a[0].localeCompare(b[0])).forEach(([name,v])=>{const tr=el("tr");[name,fmt(v.applications),fmt(v.enrollments),pct(v.enrollments,v.applications),pct(v.dropouts,v.enrollments),money(v.paid_cents)].forEach(x=>tr.append(el("td",null,x)));body.append(tr)});
}
options();$("reset").addEventListener("click",()=>{fields.forEach(k=>$(k).value="");render()});render();

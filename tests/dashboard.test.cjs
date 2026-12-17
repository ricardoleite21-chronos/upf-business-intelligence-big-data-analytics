// Executa o app real em DOM mínimo simulado; não substitui teste em navegador.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const root=path.resolve(__dirname,"..");
const output=process.env.BI_OUTPUT || path.join(root,"examples/run");
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.style={};this.value="";this.textContent="";this.handlers={};}
 append(...nodes){this.children.push(...nodes);}
 replaceChildren(...nodes){this.children=nodes;}
 get options(){return this.children;}
 addEventListener(event,fn){this.handlers[event]=fn;}
}
const ids=Object.fromEntries(["campus","course","channel","month","reset","status","metrics","funnel","months","courses","financial","table"].map(id=>[id,new Element(id)]));
const context=vm.createContext({window:{},document:{getElementById:id=>ids[id],createElement:tag=>new Element(tag)},Intl});
vm.runInContext(fs.readFileSync(path.join(output,"dashboard/dataset.js"),"utf8"),context);
vm.runInContext(fs.readFileSync(path.join(root,"dashboard/app.js"),"utf8"),context);
const rows=context.window.EDUCATION_DATA;
const f=n=>Intl.NumberFormat("pt-BR").format(n);
const total=rows.reduce((n,r)=>n+r.applications,0);
assert.equal(ids.status.textContent,f(total)+" inscrições no recorte selecionado");
assert.equal(ids.metrics.children.length,8);
assert.equal(ids.months.children.length,12);
const campus=rows[0].campus;
ids.campus.value=campus;ids.campus.handlers.change();
assert.equal(ids.status.textContent,f(rows.filter(r=>r.campus===campus).reduce((n,r)=>n+r.applications,0))+" inscrições no recorte selecionado");
ids.reset.handlers.click();
assert.equal(ids.status.textContent,f(total)+" inscrições no recorte selecionado");
console.log("5 verificações do dashboard em DOM simulado: OK");

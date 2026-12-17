"""Gera relatório visual com dados reais da execução local (não captura do dashboard HTML)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT=Path(__file__).resolve().parents[1]
base=ROOT/"examples/run/olap"
def read(name):
    with (base/name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))
k=read("query_01.csv")[0]
monthly=read("query_02.csv")
courses={}
for r in read("query_04.csv"):
    a,e=courses.get(r["course"],(0,0))
    courses[r["course"]]=(a+int(r["applications"]),e+int(r["enrollments"]))
def br(n): return f"{n:,.0f}".replace(",","." )
def percent(n): return f"{n:.1f}%".replace(".",",")
fig=plt.figure(figsize=(14,8),facecolor="#f4f6f9")
fig.text(.055,.945,"EDUCATION INTELLIGENCE",weight="bold",size=15,color="#008477")
fig.text(.055,.885,"Indicadores por coorte de inscrição",weight="bold",size=26,color="#15364b")
fig.text(.055,.845,"2023  •  Dados integralmente sintéticos  •  Execução PySpark / SQLite",color="#607686",size=12)
for i,(label,value) in enumerate([("Inscrições",br(int(k["applications"]))),("Matrículas",br(int(k["enrollments"]))),("Conversão",percent(float(k["conversion_pct"]))),("Evasão",percent(float(k["dropout_pct"])))]):
    x=.055+i*.235
    a=fig.add_axes([x,.66,.215,.145]);a.set_facecolor("white");a.set_xticks([]);a.set_yticks([])
    for spine in a.spines.values(): spine.set_visible(False)
    a.text(.06,.72,label,transform=a.transAxes,size=13,color="#607686")
    a.text(.06,.22,value,transform=a.transAxes,size=27,weight="bold",color="#15364b")
def style(ax,title):
    ax.set_facecolor("white")
    ax.set_title(title,loc="left",size=15,weight="bold",color="#15364b",pad=14)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.tick_params(length=0,labelcolor="#536d7e",labelsize=10)
a=fig.add_axes([.075,.135,.48,.42]); style(a,"Evolução mensal de matrículas")
a.bar([int(r["month"]) for r in monthly],[int(r["enrollments"]) for r in monthly],color="#1f6b85",width=.65)
a.set_xticks(range(1,13),["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"])
a.yaxis.grid(True,color="#e5edf2");a.set_axisbelow(True)
b=fig.add_axes([.72,.135,.225,.42]);style(b,"Conversão por curso")
pairs=sorted(courses.items(),key=lambda v:v[1][1]/v[1][0])
b.barh([x[0] for x in pairs],[100*x[1][1]/x[1][0] for x in pairs],color="#008477")
b.set_xlim(0,100);b.xaxis.set_major_formatter(FuncFormatter(lambda n,_:f"{int(n)}%"));b.xaxis.grid(True,color="#e5edf2");b.set_axisbelow(True)
fig.text(.055,.045,"Fonte: examples/run/olap  |  Taxas calculadas a partir dos numeradores e denominadores. Dados fictícios.",color="#607686",size=11)
fig.savefig(ROOT/"docs/assets/relatorio-executivo.png",dpi=130,bbox_inches="tight",facecolor=fig.get_facecolor())

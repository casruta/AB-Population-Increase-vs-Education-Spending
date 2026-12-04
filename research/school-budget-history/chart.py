"""Create and validate the chart-ready CSV, then render the Matplotlib figure."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
with (HERE / "school-operating-vote.csv").open(newline="") as f:
    records = list(csv.DictReader(f))

def number(row, key):
    return float(row[key]) if row[key] else None

chart = []
for r in records:
    nominal = number(r, "nominal_change_pct")
    inflation = number(r, "alberta_fiscal_inflation_pct")
    real = number(r, "real_change_pct")
    gap = number(r, "above_below_inflation_break_even_cad_m")
    assert nominal is not None
    if inflation is None:
        assert real is None and gap is None and r["outcome"] == "full_fiscal_cpi_not_available"
        result = "Pending full-year CPI"
    else:
        assert real is not None and gap is not None
        assert abs(((1 + nominal / 100) / (1 + inflation / 100) - 1) * 100 - real) < 0.000002
        assert (real > 0) == (gap > 0)
        result = ("Above inflation" if real > 0 else "Kept pace" if real == 0 else
                  "Nominal increase, real decline" if nominal > 0 else "Below inflation")
    chart.append(dict(fiscal_year=r["fiscal_year"], nominal_change_pct=nominal,
                      alberta_inflation_pct=inflation, real_change_pct=real,
                      gap_to_inflation_cad_m=gap, result=result,
                      source_url=r["source_url"], source_pdf_page=r["source_pdf_page"]))
assert [r["fiscal_year"] for r in chart] == [f"{y}-{str(y+1)[-2:]}" for y in range(2006,2027)]
closed = [r for r in chart if r["real_change_pct"] is not None]
assert len(closed) == 20
up = sum(r["real_change_pct"] > 0 for r in closed)
down = sum(r["real_change_pct"] < 0 for r in closed)
squeeze = [i for i,r in enumerate(closed) if r["result"] == "Nominal increase, real decline"]
assert [closed[i]["fiscal_year"] for i in squeeze] == ["2015-16", "2021-22", "2022-23"]

with (HERE/"chart-data.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, chart[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(chart)

bg, fg, muted, grid = "#0D1117", "#F0F6FC", "#B2C0CF", "#303C49"
blue, teal, amber, red = "#92BDFF", "#67D8B5", "#FFD089", "#ED8F8F"
plt.rcParams.update({
    "font.family":"DejaVu Sans", "font.size":11, "figure.facecolor":bg,
    "axes.facecolor":bg, "axes.labelcolor":muted, "text.color":fg,
    "xtick.color":muted, "ytick.color":muted, "svg.hashsalt":"alberta-school-budget-inflation"
})
fig, (ax, real_ax) = plt.subplots(2,1,sharex=True,figsize=(12.4,7.8),
                                  gridspec_kw={"height_ratios":[1,1.07]})
fig.subplots_adjust(left=.084,right=.960,bottom=.193,top=.739,hspace=.43)
fig.text(.084,.960,"ALBERTA  /  SCHOOL OPERATING BUDGETS",color=blue,fontsize=11,weight="bold")
fig.text(.084,.903,f"School operating budgets beat inflation in {up} of {up+down} years",
         fontsize=23,weight="bold")
fig.text(.084,.858,"In three years, the province budgeted more dollars but the vote lost purchasing power.",
         color=muted,fontsize=12.3)
fig.text(.084,.821,"Annual change versus the prior comparable budget shown in each edition  |  Fiscal years 2006–07 to 2026–27",
         color=muted,fontsize=9.7)

x = list(range(len(closed)))
all_x = list(range(len(chart)))
for axis in (ax,real_ax):
    for spine in axis.spines.values():
        spine.set_visible(False)
    axis.grid(axis="y",color=grid,linewidth=.7)
    axis.set_axisbelow(True)
    axis.tick_params(axis="both",which="both",length=0,pad=8)
    axis.yaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=0))
    axis.set_xlim(-.62,len(closed)+.77)
    axis.axvspan(len(closed)-.49,len(closed)+.77,facecolor="#1B2530",zorder=0)
    axis.axhline(0,color="#8292A1",linewidth=.9,zorder=2)

ax.text(0,1.13,"01    Budget change and inflation",transform=ax.transAxes,weight="bold",fontsize=12)
ax.plot(x,[r["nominal_change_pct"] for r in closed],color=blue,lw=1.8,
        marker="o",ms=4.1,label="Nominal budget change",zorder=3)
ax.plot(x,[r["alberta_inflation_pct"] for r in closed],color=amber,lw=1.7,
        ls=(0,(4,2)),marker="D",ms=3.4,label="Alberta inflation",zorder=3)
last = chart[-1]
ax.plot(len(closed),last["nominal_change_pct"],marker="o",ms=6,ls="none",
        mfc=bg,mec=blue,mew=1.7,zorder=4)
ax.annotate(f"{last['nominal_change_pct']:+.1f}% budget",(len(closed),last["nominal_change_pct"]),
            xytext=(0,10),textcoords="offset points",ha="center",color=blue,fontsize=8)
ax.legend(handles=[Line2D([],[],c=blue,lw=1.8,marker="o",ms=4,label="Budget change"),
                   Line2D([],[],c=amber,lw=1.8,ls="--",marker="D",ms=3.5,label="Alberta inflation")],
          loc="lower right",bbox_to_anchor=(1,1.05),ncol=2,frameon=False,fontsize=9.3)
ax.set_ylim(-4,11)
ax.set_yticks([-3,0,3,6,9])

real_ax.text(0,1.13,"02    Change after inflation",transform=real_ax.transAxes,weight="bold",fontsize=12)
for i,r in enumerate(closed):
    v=r["real_change_pct"]
    color=amber if i in squeeze else teal if v>=0 else red
    real_ax.bar(i,v,width=.64,color=color,zorder=3)
    if i in squeeze:
        real_ax.annotate(f"{v:.1f}%",(i,v),xytext=(0,-6),textcoords="offset points",
                         ha="center",va="top",color=amber,weight="bold",fontsize=9)
real_ax.text(len(closed),-.35,"Full-year CPI\nnot available",ha="center",va="top",color=muted,fontsize=8)
real_ax.legend(handles=[Patch(fc=teal,label="Above inflation"),Patch(fc=red,label="Nominal and real decline"),
                        Patch(fc=amber,label="Budget rose, but fell after inflation")],
               loc="lower right",bbox_to_anchor=(1,1.05),ncol=3,frameon=False,fontsize=9.1)
real_ax.set_ylim(-4.6,7.4)
real_ax.set_yticks([-4,-2,0,2,4,6])
ticks=sorted({0,2,4,6,9,11,13,15,16,18,20})
real_ax.set_xticks(ticks,[chart[i]["fiscal_year"][2:].replace("-","–") for i in ticks], fontsize=10)
real_ax.set_xlabel("Fiscal year (April to March)",labelpad=11,fontsize=9.5)
for tick,i in zip(real_ax.get_xticklabels(),ticks):
    if i in squeeze:
        tick.set_color(amber)
        tick.set_weight("bold")

fig.text(.084,.085,"Scope: the voted program for school operations (Early Childhood Services through Grade 12), not all funding or actual spending.",
         color=muted,fontsize=8.8)
fig.text(.084,.057,"Sources: Alberta Government Estimates; Statistics Canada table 18-10-0004-01 (Alberta all-items CPI).",
         color=muted,fontsize=8.8)
fig.savefig(HERE/"school-budget-inflation.svg",metadata={"Date":None,"Title":"Alberta school budgets and inflation"})
fig.savefig(HERE/"school-budget-inflation.png",dpi=142,metadata={"Title":"Alberta school budgets and inflation"})
plt.close(fig)

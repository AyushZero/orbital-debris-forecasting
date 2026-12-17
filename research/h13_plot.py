"""Render H13 loss and coverage comparisons."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.h13 import ROOT,load

names={"agena":"Agena","delta":"Delta","sl16":"SL-16","ablestar":"Ablestar",
       "centaur14":"Centaur","ariane":"Ariane 2","pegasus":"Pegasus"}
rows={(r["event"],r["method"]):r for r in load(ROOT/"summary.csv")}
pairs={r["event"]:r for r in load(ROOT/"paired.csv") if r["method"]=="joint"}
fig,(a,b)=plt.subplots(1,2,figsize=(11,5))
fig.subplots_adjust(left=.12,right=.97,top=.77,bottom=.22,wspace=.24)
fig.text(.04,.9,"Orbital geometry and 30-day error radii",weight="bold",fontsize=17,color="#14384c")
fig.text(.04,.83,"2025  •  5,735 forecasts across seven held-out launch groups  •  2024 calibration",fontsize=10)
a.set_title("Change in quantile loss (km)",loc="left",weight="bold")
b.set_title("Coverage with both features (%)",loc="left",weight="bold")
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.grid(axis="x",color="#dce6ec")
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6)
    ax.set_ylim(-.6,6.6)
a.axvline(0,color="#687880",ls="--")
b.axvline(90,color="#687880",ls="--")
a.set_yticks(range(7),list(names.values())[::-1])
b.set_yticks([])
for i,g in enumerate(names):
    p=pairs[g]
    r=rows[g,"joint"]
    y=6-i
    a.plot([float(p["low"]),float(p["high"])],[y,y],color="#147478",lw=2)
    a.scatter(float(p["mean_change"]),y,c="#147478",zorder=3)
    for k,label,c in (("min_window","Worst window","#b85125"),("coverage","Full year","#147478")):
        b.scatter(100*float(r[k]),y,c=c,label=label if not i else None)
b.legend(loc="upper center",bbox_to_anchor=(.5,-.09),ncol=2,frameon=False)
fig.text(.03,.05,"Negative values favour geometry. Lines show 95% object bootstrap ranges. The coverage target is 90%.",fontsize=9)
for ext in ("png","pdf"):
    fig.savefig(ROOT/("comparison."+ext),dpi=100)


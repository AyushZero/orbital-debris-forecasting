"""Two-panel rolling forecast audit, no model fitting."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path("results/adaptive-sgp4-v1")


def read(name):
    with (ROOT/name).open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows=read("metrics.csv")
    windows=[r for r in rows if r["method"]=="adaptive" and r["window"]!="pooled"]
    days=[int(r["window"]) for r in windows]
    delta=np.array([float(r["delta"]) for r in windows])
    fig,(a,b)=plt.subplots(1,2,figsize=(11.5,4.6))
    fig.subplots_adjust(left=.075,right=.97,wspace=.28,bottom=.23,top=.74)
    fig.text(.03,.91,"CZ-6A  /  Nine 30-day forecast windows",fontsize=17,weight="bold",color="#153349")
    fig.text(.03,.835,"5,414 matched forecasts from 736 fragments. Each window uses the latest eligible element per fragment.",fontsize=10)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.grid(axis="y",color="#e2e7eb")
        ax.set_axisbelow(True)
        ax.set_xticks(days)
        ax.tick_params(length=0,labelsize=9)
        ax.set_xlabel("Days from archive window start",labelpad=8)
    a.set_title("A   Adaptive minus SGP4 median error (km)",loc="left",weight="bold",size=11)
    a.bar(days,delta,color=np.where(delta<0,"#08766d","#bc5424"),width=26)
    a.axhline(0,color="#385468",lw=1)
    for x,y in zip(days,delta):
        a.text(x,y+(-25 if y<0 else 10),f"{y:+.0f}" if y else "0",ha="center",fontsize=9)
    a.set_ylim(-420,240)
    b.set_title("B   SGP4 errors inside the predicted radius",loc="left",weight="bold",size=11)
    b.axhline(90,color="#385468",linestyle="--",lw=1)
    for rule,color,label in (("constant","#966333","Constant"),("frozen","#065e76","Frozen ML")):
        group=[r for r in read("audit/controls.csv") if r["rule"]==rule and r["day"]!="pooled"]
        assert [int(r["day"]) for r in group]==days
        b.plot(days,[100*float(r["coverage"]) for r in group],"o-",color=color,label=label,lw=2,ms=5)
    b.set_yticks(range(50,101,10),[str(k)+"%" for k in range(50,101,10)])
    b.set_ylim(50,103)
    b.legend(loc="lower right",frameon=False,ncol=2,fontsize=9)
    fig.text(.03,.035,"Negative bars favour the correction. The dashed line marks 90% coverage. Later catalogue fits supply the reference positions.",size=9)
    for ext in ("png","pdf"):
        fig.savefig(ROOT/("windows."+ext),dpi=105)
    plt.close(fig)


if __name__=="__main__":
    main()

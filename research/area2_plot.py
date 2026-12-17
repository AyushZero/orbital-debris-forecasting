"""Generate a two-panel figure directly from the two score tables."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT=Path("results")
DEST=ROOT/"area-v2/report"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    rep=read(ROOT/"pilot-compiled-v1/supplement/summary.csv")
    common={r["event"]:r for r in read(DEST/"common.csv")}
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11.5,5.2))
    fig.subplots_adjust(left=.14,right=.97,bottom=.24,top=.76,wspace=.62)
    fig.text(.022,.935,"30-day position discrepancies across debris groups",size=17,weight="bold",color="#132f43")
    fig.text(.022,.866,"Changes in median error relative to each panel’s baseline. Negative values favour the tested model.",size=10)
    colors=["#277686","#cc6729","#48428e","#943451"]
    for panel in (ax,bx):
        panel.axvline(0,color="#566876",lw=1)
        panel.spines[:].set_visible(False)
        panel.tick_params(length=0,pad=5,labelsize=9)
        panel.xaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=0))
        panel.set_axisbelow(True)
        panel.grid(axis="x",color="#dfe5e8",lw=.7)
    ax.set_title("A    Five fits vs fixed drag",loc="left",pad=12,fontsize=12,weight="bold")
    ax.set_xticks(np.arange(-12,7,3))
    groups=["cosmos1408","fengyun","both2009"]
    ax.set_yticks([2,1,0],["Cosmos-1408\nn = 50","Fengyun-1C\nn = 36","2009 collision\nn = 49"])
    for j,m in enumerate(["density","encoder","joint"]):
        for i,g in enumerate(groups):
            r=next(r for r in rep if r["event"]==g and r["model"]==m)
            x=100*(np.array([float(r[f"s{s}"]) for s in range(5)])/float(r["fixed"])-1)
            y=2-i+(1-j)*.235
            ax.plot([min(x),max(x)],[y,y],lw=1,color=colors[j])
            ax.scatter(x,y+np.linspace(-.045,.045,5),s=27,c=colors[j],edgecolors="white",lw=.45,zorder=3,
                       label=["Density","Encoder","Joint"][j] if i==0 else None)
    bx.set_title("B    New areas vs energy prior",loc="left",pad=12,fontsize=12,weight="bold")
    events=["noaa17","yunhai","cz6a","resurs-late"]
    names=["NOAA-17","Yunhai 1-02","CZ-6A","Resurs O1 (late)"]
    pos=np.arange(4)[::-1]
    bx.set_yticks(pos,[f"{name}\nn = {common[k]['common']}" for k,name in zip(events,names)])
    for j,m in enumerate(["scalar","ensemble","guard_scalar","guard_ensemble"]):
        x=[100*(float(common[k][m])/float(common[k]["prior"])-1) for k in events]
        bx.scatter(x,pos+(1.5-j)*.19,c=colors[j],s=38,marker=["s","o","D","^"][j],
                   label=["4× prior","Encoder v2","Guarded 4×","Guarded v2"][j])
    for panel in (ax,bx):
        panel.margins(x=.1,y=.12)
        panel.legend(loc="upper center",bbox_to_anchor=(.5,-.105),frameon=False,ncol=3 if panel is ax else 2,
                     handletextpad=.1,columnspacing=.9,fontsize=9)
    fig.text(.022,.028,"Each point in A represents one fit. Panel B uses matched cases and a five-fit geometric mean for v2. Sample sizes count fragments.",fontsize=9,color="#44586a")
    for ext in ("pdf","png"):
        fig.savefig(DEST/("comparison."+ext),dpi=120)
    plt.close(fig)


if __name__=="__main__":
    main()

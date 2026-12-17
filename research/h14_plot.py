"""Render the sealed H14 scores and the exploratory feedback series."""
import matplotlib.pyplot as plt
from research.h14 import ROOT,load


def main():
    tab=load(ROOT/"summary.csv")
    win=load(ROOT/"exploratory/windows.csv")
    groups=[r["event"] for r in tab if r["method"]=="joint"]
    fig,(left,right)=plt.subplots(1,2,figsize=(11,4.5),layout="constrained")
    for name,label,color,marker in [("joint","Geometry","#64748b","s"),("weather","Weather + geometry","#bd520c","^"),
                                   ("bstar_ml","Extra B*","#006c78","o")]:
        xs=[float(r["loss"]) for r in tab if r["method"]==name]
        left.scatter(xs,[i+{"joint":-.18,"weather":0,"bstar_ml":.18}[name] for i in range(8)],
                     color=color,marker=marker,label=label,s=35)
    left.set_yticks(range(8),groups)
    left.invert_yaxis()
    left.set_xscale("log")
    left.set_xlabel("90th percentile loss (km, log scale)")
    left.set_title("Lower loss across all eight groups",loc="left")
    right.axhline(90,ls=":",color="#4b5563",label="90% target")
    for name,label,color,marker in [("primary","Extra B*","#006c78","o"),("feedback","Feedback (exploratory)","#bd520c","^")]:
        rows=[r for r in win if r["group"]=="cz4" and r["method"]==name]
        right.plot([float(r["day"]) for r in rows],[100*float(r["coverage"]) for r in rows],
                   marker=marker,color=color,label=label,alpha=.85)
    right.set(ylim=(50,102),xticks=range(40,321,40),xlabel="2025 window day",ylabel="Coverage (%)")
    right.set_title("CZ-4 still misses the target",loc="left")
    for ax in (left,right):
        ax.grid(axis="x",alpha=.18)
        ax.spines[["top","right"]].set_visible(False)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.18),fontsize=8,ncol=3,frameon=False)
    fig.savefig(ROOT/"h14.png",dpi=180)
    fig.savefig(ROOT/"h14.svg")


if __name__=="__main__":
    main()

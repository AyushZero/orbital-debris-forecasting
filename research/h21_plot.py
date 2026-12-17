"""Plot historical overlap and date sensitivity from the sealed diagnostic table."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt

def main():
    root = Path("results/h21-v1")
    with (root/"diagnostics/weather.csv").open() as f:
        rows = sorted(csv.DictReader(f),key=lambda r:int(r["day"]))
    fig,axes = plt.subplots(2,1,figsize=(11,6),sharex=True,layout="constrained")
    for ax,k,label in zip(axes,("coverage","loss"),("Mean coverage (%)","Mean pinball loss (km)")):
        ax.axvspan(240,280,color="#ebe7dc")
        for method,name,color,marker in (("solar95","Solar floor","#737986","o"),
                  ("bounded","Bounded","#036c78","."),("stress","Stress rule (post hoc)","#b44423","D")):
            subset = [r for r in rows if method!="stress" or r["stress_loss"]!=r["bounded_loss"]]
            ax.scatter([int(r["day"]) for r in subset],[float(r[method+"_"+k])*(100 if k=="coverage" else 1)
                       for r in subset],label=name,s=32,marker=marker,edgecolors=color,
                       facecolors=color if marker=="." else "none")
        ax.set_ylabel(label)
        ax.grid(axis="y",alpha=.2)
        ax.spines[["right","top"]].set_visible(False)
    axes[0].axhline(90,ls="--",lw=.8,color="#616161")
    axes[0].legend(ncol=3,loc="lower left",frameon=False)
    axes[0].set_ylim(40,103)
    axes[1].set_xticks([20,60,100,122,157,200,240,262,280,317])
    axes[1].set_xlabel("2025 cutoff offset from 1 January (days)")
    fig.suptitle("Coverage and loss across 17 launch groups   |   Shading marks the excluded period")
    for suffix in ("png","svg"):
        fig.savefig(root/("dates."+suffix),dpi=180)

if __name__=="__main__":
    main()

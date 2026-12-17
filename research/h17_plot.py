"""Visualize day 260 and the timing sensitivity of H17 estimates."""
import matplotlib.pyplot as plt
from research.h17 import ROOT, load, col


def main():
    fig, (left,right) = plt.subplots(1,2,figsize=(11,4.2),layout="constrained")
    weather = load(ROOT/"weather.csv")
    left.plot(col(weather,"day"),col(weather,"flux"),color="#006c78")
    left.axvspan(250,256,color="#e2a54a",alpha=.26,label="Recent seven days")
    left.axvline(260,ls="--",color="#702f39",label="September 18 cutoff")
    left.set(title="Solar flux fell and then rebounded",xlabel="Days after January 1, 2025",ylabel="F10.7")
    left.legend(frameon=False,fontsize=8)
    tab = load(ROOT/"macro.csv")
    for key,label,style in [("joint","H16 combined","o-"),("peak","Peak adjustment","x--"),
                            ("constant","Fixed multiplier","s:")]:
        values = [100*float(r["gap"]) for r in tab if r["method"]==key and
                  r["start"]!="all" and r["scope"]=="all"]
        right.plot([25,35,45],values,style,label=label,markersize=8)
    right.set(title="Only the first schedule changed",xticks=[25,35,45],
              xlabel="First day of eight-window schedule",ylabel="Mean absolute gap (percentage points)")
    right.legend(frameon=False,fontsize=8)
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
    for ext in ("svg","png"):
        fig.savefig(ROOT/("h17."+ext),dpi=180)


if __name__=="__main__":
    main()

"""Render archive availability and equal-launch coverage."""
import matplotlib.pyplot as plt
import numpy as np
from research.h16 import ROOT, load, DATES


def main():
    fig, (left,right) = plt.subplots(1,2,figsize=(11,4.4),layout="constrained")
    counts = load(ROOT/"archive_counts.csv")
    labels = ["26","27","28","29","30","1","2","3","4"]
    for cohort, name in zip(("h13-v2","h14-v1","h15-v1"),("H13","H14","H15")):
        values = [int(r["epochs"]) for r in counts if r["cohort"]==cohort]
        left.plot(range(9),values,"o-",label=name,markersize=4)
    left.axvspan(2.5,4.5,color="#ba4730",alpha=.1)
    left.set_xticks(range(9),labels)
    left.set(title="Catalogue records near the day 120 cutoff",ylabel="Retained epochs",
             xlabel="April 26 to May 4, 2025 (UTC)")
    windows = load(ROOT/"windows.csv")
    right.axhline(90,ls=":",color="gray")
    for method, label, symbol in (("feedback","Original feedback","o"),("joint","Combined correction","s")):
        values = [100*np.mean([float(r["coverage"]) for r in windows
                              if r["method"]==method and int(r["day"])==d]) for d in DATES[2025]]
        right.plot(list(DATES[2025]),values,marker=symbol,label=label)
    right.set_xticks(list(DATES[2025]))
    right.set(title="Coverage on nine fresh launch groups",ylabel="Mean coverage (%)",
              xlabel="Days after January 1, 2025",ylim=(35,102))
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.16),ncol=3,frameon=False)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("h16."+ext),dpi=180)


if __name__ == "__main__":
    main()

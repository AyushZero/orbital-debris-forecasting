"""Create a review figure from the mutually exclusive outcome accounting."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.catalogue_reference import OUT


def main():
    with (OUT/"selection.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["cloud"]=="all"]
    fig, ax = plt.subplots(figsize=(10.5,4.4))
    fig.subplots_adjust(left=.12,right=.97,top=.73,bottom=.30)
    fig.text(.04,.90,"Which fragments can be scored at each horizon?",fontsize=17,weight="bold")
    fig.text(.04,.81,"5,143 fragments met the initial observation requirement. Each fragment appears once per horizon.",fontsize=10)
    fields = [("ok","Scored","#17635f"),("recorded_decay_before_window","Earlier decay","#cc6838"),
              ("gap_around_target","Gap near target","#658daf"),("window_clipped","Window clipped","#9a86bc"),
              ("observations_end_early","Track ended","#797f83"),("propagation_failure","SGP4 failure","#c8c9ca")]
    starts = [0]*len(rows)
    for key,desc,color in fields:
        counts = [int(r[key] or 0) for r in rows]
        ax.barh(range(len(rows)),counts,left=starts,label=desc,color=color,height=.68)
        for i,n in enumerate(counts):
            if n>=350:
                ax.text(starts[i]+n/2,i,f"{n:,}",ha="center",va="center",color="white",weight="bold")
            starts[i]+=n
    assert starts==[int(r["eligible"]) for r in rows]
    ax.set_xlim(0,max(starts))
    ax.set_yticks(range(len(rows)),[r["horizon"]+" days" for r in rows])
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    ax.legend(loc="upper center",bbox_to_anchor=(.49,-.04),ncol=3,frameon=False,fontsize=10)
    fig.text(.04,.045,"Missing observations are classified in order by window clipping, recorded decay, early track end and local gaps.",fontsize=9)
    fig.savefig(OUT/"coverage.pdf")
    fig.savefig(OUT/"coverage.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    main()

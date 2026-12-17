"""Plot percent changes against matched raw SGP4, without combining event scales."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from research.phase_ml import ROOT, OUT, EVENTS
from research.event_adaptation import DEST
from research.tle_pool import records

def main():
    phase=records(OUT/"summary.csv")
    local=records(DEST/"summary.csv")
    fig,axes=plt.subplots(1,2,figsize=(13,5.6))
    fig.subplots_adjust(left=.146,right=.98,top=.69,bottom=.24,wspace=.62)
    fig.text(.026,.923,"Does correcting SGP4 reduce 30-day position error?",fontsize=19,weight="bold",color="#182b40")
    fig.text(.027,.85,"Change in median error relative to SGP4 on the same fragments. Negative values favour the correction.",fontsize=11,color="#465466")
    groups=[
        ("A   Unseen event",phase,[("smooth","Median B*"),("basic","Basic ML"),("history","History ML"),("combined","Median B* + ML")]),
        ("B   Earlier data from the same event",local,[("constant","Constant · day 90"),("history","History · day 60"),("history","History · day 90"),("history","History · day 120")])]
    for idx,(title,rows,models) in enumerate(groups):
        ax=axes[idx]
        ax.set_title(title,loc="left",pad=15,fontsize=12,weight="bold",color="#182b40")
        for j,event in enumerate(EVENTS):
            for i,(model,label) in enumerate(models):
                def find(name):
                    line,=[r for r in rows if r["model"]==name and r["event"]==event and
                           (r["day"]==label.split()[-1] if idx else r["days"]=="30")]
                    return float(line["median_km"]),int(line["scored"])
                ref,n=find("sgp4" if idx else "base")
                med,count=find(model)
                assert n==count
                pct=100*(med/ref-1)
                color="#d6f0e7" if pct<0 else "#fbe3d9"
                ink="#005b4e" if pct<0 else "#923514"
                ax.add_patch(plt.Rectangle((j-.5,i-.5),1,1,facecolor=color,ec="white",lw=3))
                ax.text(j,i-.11,f"{pct:+.2f}%",ha="center",va="center",weight="bold",color=ink,fontsize=12)
                ax.text(j,i+.21,f"n = {n:,}",ha="center",va="center",color="#465466",fontsize=9)
        ax.set(xlim=(-.5,2.5),ylim=(3.5,-.5))
        ax.set_xticks(range(3),["Fengyun-1C","Joint 2009","Cosmos-1408"])
        ax.set_yticks(range(4),[m[1] for m in models])
        ax.tick_params(length=0,pad=7,labelsize=10)
        ax.spines[:].set_visible(False)
    fig.text(.026,.095,"Panel B uses earlier labels with a seven-day gap before each cutoff. Cutoffs change the training and test populations.",fontsize=10,color="#465466")
    fig.text(.026,.045,"At day 90, all three bootstrap ranges for the history model’s median difference include zero.",fontsize=10,color="#465466")
    fig.savefig(ROOT/"comparison.pdf")
    fig.savefig(ROOT/"comparison.png",dpi=150)
    plt.close(fig)

if __name__=="__main__":
    main()


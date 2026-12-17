"""Post hoc non-learned gate and aggregate tables for the paper."""
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.confirm_eval import ROOT,PRIMARY,DAYS,read,load,save,seal,digest,col,before

GROUPS=(*PRIMARY,"dmsp13")
NAMES=["NOAA 16","Cosmos 1275","Fregat","DMSP F13"]


def simple_gate(past):
    if len(past)<20:
        return "sgp4"
    raw=col(past,"sgp4")
    ok=[m for m in ("smooth","consensus") if np.median(col(past,m))<=.95*np.median(raw)
        and np.quantile(col(past,m),.9)<=np.quantile(raw,.9)]
    return min(ok,key=lambda m:np.median(col(past,m)),default="sgp4")


def main():
    result=[]
    decisions=[]
    for phase in ("primary","reserved"):
        assert read(ROOT/(phase+".json"))["hash"]==digest(ROOT/(phase+".csv"))
    for g in GROUPS:
        folder=ROOT/g/"evaluation"
        receipt=read(folder/"complete.json")
        assert all(digest(folder/(k+".csv"))==v for k,v in receipt["hashes"].items())
        rows=load(folder/"predictions.csv")
        windows=[]
        values=[]
        for d in DAYS:
            subset=[r for r in rows if int(r["day"])==d]
            past=before(windows,min(col(subset,"origin")))
            method=simple_gate(past)
            windows.append(subset)
            values.extend(col(subset,method))
            decisions.append(dict(group=g,day=d,full_choice=subset[0]["choice"],simple_choice=method,
                n=len(subset),raw=np.median(col(subset,"sgp4")),full=np.median(col(subset,"adaptive")),
                simple=np.median(col(subset,method)),coverage=np.mean(col(subset,"sgp4")<=col(subset,"sgp4_frozen"))))
        raw=col(rows,"sgp4")
        full=col(rows,"adaptive")
        choices=Counter(r["full_choice"] for r in decisions if r["group"]==g)
        q=[r["coverage"] for r in decisions if r["group"]==g]
        result.append(dict(group=g,n=len(rows),raw=np.median(raw),smooth=np.median(col(rows,"smooth")),
            simple=np.median(values),full=np.median(full),ml_windows=choices["enhanced"]+choices["history"],
            better_windows=sum(r["full"]<r["raw"] for r in decisions if r["group"]==g),
            worse_windows=sum(r["full"]>r["raw"] for r in decisions if r["group"]==g),
            worse100=int(sum(full-raw>100)),min_coverage=min(q),max_coverage=max(q)))
    save(ROOT/"gate.csv",result)
    save(ROOT/"windows.csv",decisions)
    fig,(a,b)=plt.subplots(1,2,figsize=(11.6,4.8))
    fig.subplots_adjust(left=.12,right=.965,wspace=.27,bottom=.26,top=.75)
    fig.text(.025,.91,"30-day transfer across four debris groups",size=17,color="#173552",weight="bold")
    fig.text(.025,.835,"8,160 matched forecasts. The same fragment can appear in several of the nine windows per group.",size=10)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#e0e7ec")
        ax.tick_params(length=0,pad=6)
        ax.set_ylim(-.5,3.5)
    a.set_title("A   Median change from SGP4 (%)",loc="left",size=11,weight="bold")
    a.axvline(0,color="#596774",lw=1)
    a.set_yticks(range(4),NAMES[::-1])
    for j,(k,label,colour) in enumerate([("full","Adaptive","#0d6e81"),("simple","No ML","#b95323"),("smooth","Median B*","#684a93")]):
        a.scatter([100*(r[k]/r["raw"]-1) for r in result],np.arange(4)[::-1]+(.22-j*.22),
                  c=colour,marker=["o","s","D"][j],label=label,s=46)
    a.legend(loc="upper center",bbox_to_anchor=(.5,-.15),ncol=3,frameon=False,fontsize=9,handletextpad=.15)
    b.set_title("B   Frozen ML radius coverage (%)",loc="left",size=11,weight="bold")
    b.axvline(90,color="#596774",ls="--",lw=1)
    b.set_yticks(range(4),NAMES[::-1],fontsize=9)
    for i,g in enumerate(GROUPS):
        q=[100*r["coverage"] for r in decisions if r["group"]==g]
        b.plot([min(q),max(q)],[3-i]*2,color="#9dc2cc")
        b.scatter(q,3-i+np.linspace(-.1,.1,9),c="#0d6e81",s=27,edgecolors="white",lw=.5,zorder=3)
    b.set_xlim(0,104)
    b.set_xlabel("One dot per window. Target 90%.",fontsize=9,labelpad=9)
    fig.text(.025,.035,"Negative changes favour correction. The no-ML selector is a post hoc control. Positions are compared with later catalogue fits.",fontsize=9)
    for ext in ("pdf","png"):
        fig.savefig(ROOT/("transfer."+ext),dpi=105)
    plt.close(fig)


if __name__=="__main__":
    main()

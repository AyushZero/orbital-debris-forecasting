"""Assemble paired group changes and transfer comparisons for the manuscript."""
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
from research.h23 import ROOT,Path,load,verify,seal,digest,save_csv,log
from research.h23_report import summarize,col


def main():
    paths=[Path(__file__),ROOT/"checks/complete.json",ROOT/"transfer/inputs.json"]
    rows,changes,failures=[],[],[]
    for panel in ("folds","external"):
        base=ROOT/("report-"+panel)
        dirs=[base,*[ROOT/d/panel for d in ("followup","half","broad","stress")]]
        seen={}
        for folder in dirs:
            receipt=folder/"complete.json"
            verify(receipt)
            paths.append(receipt)
            for r in load(folder/"macro.csv"):
                if r["unit"]!="all":
                    continue
                k=r["scope"],r["method"]
                if k in seen:
                    for field in ("coverage","minimum","radius","loss","n"):
                        np.testing.assert_allclose(float(seen[k][field]),float(r[field]),rtol=1e-11)
                else:
                    seen[k]=r
                    rows.append(dict(panel=panel,**r))
        dest=dirs[-1]
        agg=defaultdict(list)
        for r in load(dest/"summary.csv"):
            if r["scope"] in ("primary","extra_primary"):
                agg[r["scope"],r["group"],r["method"]].append(r)
        keys=("coverage","minimum","radius","loss")
        for (scope,g,m),b in agg.items():
            if m=="full":
                continue
            ref=agg[scope,g,"full"]
            changes.append(dict(panel=panel,scope=scope,group=g,method=m,
                **{k:col(b,k).mean()-col(ref,k).mean() for k in keys}))
        for day in ("122","317"):
            b=[r for r in load(dest/"windows.csv") if r["day"]==day]
            for m in sorted({r["method"] for r in b}):
                w=[r for r in b if r["method"]==m]
                failures.append(dict(panel=panel,day=day,method=m,n=int(col(w,"n").sum()),
                    coverage=col(w,"coverage").mean(),worst=min(col(w,"coverage")),
                    loss=col(w,"loss").mean()))
    for p in paths[1:]:
        verify(p)
    for name,data in (("comparison",rows),("changes",changes),("failures",failures)):
        p=ROOT/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout="constrained")
    labels=[("full","Original"),("pool","Pooled"),("average","Broader average"),
            ("support","Extra protection"),("compromise","Compromise")]
    colors=["#667085","#185a9d","#098477","#b14a0b","#843d8b"]
    for ax,panel,title in zip(axes,("folds","external"),("17 held-out launches","28 additional launches")):
        index={r["method"]:r for r in rows if r["panel"]==panel and r["scope"]=="primary"}
        base=index["full"]
        for j,(m,label) in enumerate(labels):
            r=index[m]
            dx=100*(float(r["radius"])/float(base["radius"])-1)
            dy=100*(float(r["minimum"])-float(base["minimum"]))
            ax.scatter(dx,dy,s=92 if j!=4 else 46,marker=["o","s","D","o","x"][j],
                       color=colors[j],label=label,zorder=3)
        ax.axvline(0,color="#999999",lw=.8)
        ax.axhline(0,color="#999999",lw=.8)
        ax.set_title(title)
        ax.set_xlabel("Change in mean radius (%)")
        ax.grid(alpha=.16)
        ax.margins(.16)
        ax.spines[["right","top"]].set_visible(False)
    axes[0].set_ylabel("Change in mean minimum coverage (points)")
    fig.suptitle("Smaller radii and better worst-window coverage fall in the upper left",fontsize=13)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=5,frameon=False)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("transfer."+ext),dpi=170)
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H23e Summary tables and figures complete. Historical receipts verified.")


if __name__=="__main__":
    main()

"""Explore whether bounding disagreement preserves the blend's advantage."""
import numpy as np
import matplotlib.pyplot as plt
from research.h19 import ROOT, SCHEDULES, REFERENCE, load, save_csv, seal, digest, verify, metrics


def guarded(blend, fixed):
    return {
        "floor": np.maximum(blend, .85*fixed),
        "bounds": np.clip(blend,.85*fixed,1.15*fixed),
        "pool": blend**.75*fixed**.25,
    }


def main():
    verify(ROOT/"complete.json")
    dest = ROOT/"guard"
    dest.mkdir(exist_ok=True)
    summaries, windows, omissions, changed = [], [], [], []
    for start in (*SCHEDULES,*REFERENCE):
        rows = load(ROOT/str(start)/"calibrated.csv")
        output = []
        for group in sorted({r["group"] for r in rows}):
            batch = [r for r in rows if r["group"]==group]
            y,blend,fixed,day = (np.array([float(r[k]) for r in batch]) for k in ("error","blend","fixed","day"))
            methods = dict(blend=blend,fixed=fixed,**guarded(blend,fixed))
            for i,row in enumerate(batch):
                output.append(dict(id=row["id"],group=group,day=row["day"],epoch=row["epoch"],
                                   error=y[i],**{m:x[i] for m,x in methods.items()}))
            for name,x in methods.items():
                by_day = []
                for d in sorted(set(day)):
                    mask = day==d
                    by_day.append(dict(start=start,group=group,day=int(d),method=name,**metrics(y[mask],x[mask])))
                windows.extend(by_day)
                stats = metrics(y,x)
                summaries.append(dict(start=start,group=group,method=name,**stats,
                                      gap=abs(stats["coverage"]-.9),minimum=min(r["coverage"] for r in by_day),
                                      low=sum(r["coverage"]<.8 for r in by_day),windows=len(by_day)))
                changed.append(dict(start=start,group=group,method=name,n=len(batch),
                                    raised=int(np.sum(x>blend+1e-9)),lowered=int(np.sum(x<blend-1e-9))))
                if start in SCHEDULES:
                    for i,d in enumerate(SCHEDULES[start],1):
                        mask = day!=d
                        result = metrics(y[mask],x[mask])
                        omissions.append(dict(position=i,method=name,gap=abs(result["coverage"]-.9),
                                              loss=result["loss"]))
        save_csv(dest/(str(start)+".csv"),output)
    keys = ("loss","coverage","gap","minimum","median_km","mean_excess")
    methods = list(methods)
    macro = []
    for scope,starts in (("new",SCHEDULES),("reference",REFERENCE),*[(str(s),[s]) for s in (*SCHEDULES,*REFERENCE)]):
        for method in methods:
            selection = [r for r in summaries if r["start"] in starts and r["method"]==method]
            macro.append(dict(scope=scope,method=method,**{k:np.mean([r[k] for r in selection]) for k in keys},
                              low=sum(r["low"] for r in selection),windows=sum(r["windows"] for r in selection)))
    sensitivity = []
    for i in range(1,9):
        for name in methods:
            subset = [r for r in omissions if r["position"]==i and r["method"]==name]
            sensitivity.append(dict(position=i,method=name,
                               **{k:np.mean([r[k] for r in subset]) for k in ("loss","gap")}))
    for name,table in (("macro",macro),("groups",summaries),("windows",windows),
                       ("changed",changed),("sensitivity",sensitivity)):
        save_csv(dest/(name+".csv"),table)
    seal(dest/"complete.json",dict(inputs=digest(ROOT/"complete.json"),
        tables={p.name:digest(p) for p in dest.glob("*.csv")}))
    fig,axes = plt.subplots(1,2,figsize=(10,4.5),layout="constrained")
    for title,scope,ax in zip(("Additional schedules","Earlier schedules"),("new","reference"),axes):
        rows = [r for r in macro if r["scope"]==scope]
        labels = {"blend":"H18 blend","fixed":"Fixed","bounds":"Two-sided bounds","floor":"Lower bound","pool":"Pooling"}
        for row in rows:
            x,y = row["loss"],100*row["gap"]
            ax.scatter(x,y,color="#006874" if row["method"]=="bounds" else "#466078")
            offsets = dict(blend=(5,8),fixed=(-33,-12),bounds=(5,4),floor=(5,-12),pool=(5,4))
            ax.annotate(labels[row["method"]],(x,y),xytext=offsets[row["method"]],
                        textcoords="offset points",fontsize=8)
        ax.set(title=title,xlabel="90th percentile loss (km)",ylabel="Mean absolute gap (pp)")
        ax.margins(x=.23,y=.2)
        ax.grid(alpha=.15)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("coverage-tradeoff."+ext),dpi=180)


if __name__=="__main__":
    main()

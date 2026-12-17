"""Cross-year paired results. Never pool overlapping years into one estimate."""
import numpy as np
import matplotlib.pyplot as plt
from research.h25_report import ROOT,Path,load,read,verify,digest,seal,save_csv,log,report,GROUPS,col
from research.h25_pool import pooled,adjustment
from research.h24_model import POOLS

YEARS=(2023,2024,2025)
PLOT=[("joint","Primary combination","#965022"),("pool_raw","Exploratory pool","#007574"),
      ("pool_budget","Pool at source budget","#485eaa")]


def figure(rows):
    fig,axes=plt.subplots(1,3,figsize=(12,4.7),layout="constrained")
    for ax,k,label in zip(axes,("radius_pct","coverage_pp","loss_delta"),
              ("Mean radius (%)","Coverage (percentage points)","Pinball loss (km)")):
        ax.axvline(0,color="#656e75",ls="--",lw=1)
        for i,y in enumerate(YEARS):
            for j,(m,title,color) in enumerate(PLOT):
                r=next(r for r in rows if r["year"]==y and r["method"]==m)
                x=r[k]
                yy=i+(j-1)*.19
                ax.hlines(yy,0,x,color=color,lw=2)
                ax.scatter(x,yy,label=title if i==0 else None,color=color,s=46)
        ax.set_ylim(2.48,-.48)
        ax.margins(x=.13)
        ax.set_yticks(range(3),list(map(str,YEARS)) if k=="radius_pct" else [""]*3)
        ax.set_title(label,fontsize=11)
        ax.spines[["right","left","top"]].set_visible(False)
        ax.grid(axis="x",alpha=.15)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=3,frameon=False)
    fig.suptitle("Changes from the calibrated H24 model across six eccentric launches",fontsize=14)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("tradeoffs."+ext),dpi=155)


def main():
    receipts=[ROOT/"audit.json",ROOT/"transfer/inputs.json",ROOT/"pool/inputs.json",ROOT/"inputs.json",
              ROOT/"model.json",ROOT/"bridge/inputs.json"]
    changes,groups,intervals,budgets=[],[],[],[]
    for year in YEARS:
        bridge=year==2024
        locations=[ROOT/"bridge"] if bridge else [ROOT/("scores-"+str(year)),ROOT/"pool"/str(year)]
        if not bridge:
            receipts.append(ROOT/"missing"/str(year)/"complete.json")
        for pool in POOLS:
            f=ROOT/"bridge"/pool if bridge else ROOT/"fit"/str(year-1)/pool
            receipts.append(f/"complete.json")
            params=read(f/"params.json")
            assert not set(params["held"]).intersection(params["source"])
            assert abs(params["budget"]/params["reference"]-.95)<1e-10
            validation=[r for c in POOLS if c!=pool for r in load(f/(c+".csv"))]
            assert all(float(r["origin"])-float(r["last"])>=5*86400 for r in validation)
            factors=params["factors"]
            group=np.array([r["group"] for r in validation])
            pred={k:col(validation,k)*factors[k] for k in ("joint","phase","normalized")}
            ref=col(validation,"enhanced")*factors["h24"]
            pred["pool_budget"]=pooled(ref,pred["phase"],pred["joint"])*adjustment(f)
            if "blend_budget" in factors:
                pred["blend_budget"]=np.sqrt(ref*col(validation,"broad"))*factors["blend_budget"]
            for k,v in pred.items():
                estimate=np.mean([v[group==g].mean() for g in sorted(set(group))])
                np.testing.assert_allclose(estimate,params["budget"],rtol=1e-11)
                budgets.append(dict(source=year-1,held=pool,method=k,budget=params["budget"],mean=estimate))
        for i,src in enumerate(locations):
            receipts.append(src/"complete.json")
            summary=load(src/"summary.csv")
            macro={r["method"]:r for r in load(src/"macro.csv") if r["unit"]=="all" and r["scope"]=="primary"}
            ref=macro["h24"]
            for m,r in macro.items():
                if i and m=="h24":
                    continue
                for g in GROUPS:
                    b=[a for a in summary if a["method"]==m and a["scope"]=="primary" and a["group"]==g]
                    assert len(b)==4
                    groups.append(dict(year=year,group=g,method=m,**{k:np.mean(col(b,k)) for k in
                            ("coverage","loss","radius","minimum")}))
                changes.append(dict(year=year,**r,radius_pct=100*(float(r["radius"])/float(ref["radius"])-1),
                   coverage_pp=100*(float(r["coverage"])-float(ref["coverage"])),
                   minimum_pp=100*(float(r["minimum"])-float(ref["minimum"])),
                   loss_delta=float(r["loss"])-float(ref["loss"])))
            for r in load(src/"intervals.csv"):
                if r["reference"]=="h24":
                    k=r["metric"]
                    np.testing.assert_allclose(float(r["estimate"]),float(macro[r["method"]][k])-float(ref[k]),atol=1e-9)
                    intervals.append(dict(year=year,**r))
    for receipt in receipts:
        verify(receipt)
    paths=[Path(__file__),*receipts]
    for name,table in (("comparison",changes),("groups",groups),("intervals",intervals),("budgets",budgets)):
        p=ROOT/(name+".csv")
        save_csv(p,table)
        paths.append(p)
    figure(changes)
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H25e Verified {len(budgets)} source budgets, all paired point estimates and report receipts. Chart saved.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()

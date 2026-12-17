"""Summarize the conditional historical policy and paired sensitivity plots."""
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
from research.h24_audit import ROOT,OLD,GROUPS,load,verify,Path,seal,save_csv,digest,log
from research.h24_stats import compare,SCOPES
from research.h23_report import summarize
from research.h18 import col
from research.h22_audit import key


def policy():
    folder=OLD/"broad/external"
    verify(folder/"complete.json")
    features=load(folder/"predictions.csv")
    # Both policies use the same broader model outside the six eccentric launches.
    assert {r["group"] for r in features if float(r["ecc"])>.1}==set(GROUPS)
    assert all((float(r["ecc"])>.1)==(r["group"] in GROUPS) for r in features)
    def summary(kind):
        original=[r for r in load(folder/(kind+".csv")) if r["method"]=="broad"
                  and int(r["start"]) in SCOPES["primary"] and r.get("scope","primary")=="primary"]
        def rowkey(r):
            return r["group"],r["start"],r.get("day","")
        spec={rowkey(r):r for r in load(ROOT/"scores"/(kind+".csv")) if r["method"]=="scaled"
              and int(r["start"]) in SCOPES["primary"] and r.get("scope","primary")=="primary"}
        new=[]
        for r in original:
            v=spec.pop(rowkey(r)) if r["group"] in GROUPS else r
            assert r["n"]==v["n"]
            new.append(dict(v,method="conditional"))
        assert not spec
        return original,new
    macro=[]
    for table in summary("summary"):
        keys=("loss","coverage","minimum","radius","median","excess","gap")
        values=[{**{k:float(r[k]) for k in keys},**{k:int(r[k]) for k in
                  ("n","windows","low")}} for r in table]
        macro.append(dict(method=table[0]["method"],**summarize(values)))
    a,b=summary("windows")
    intervals,influence=[],[]
    compare("conditional",a+b,"broad","conditional",intervals,influence)
    return dict(policy=macro,paired=intervals,omissions=influence)


def plot(paths):
    data=[]
    for label,folder,a,b in [
        ("2025   Specialist vs H23 broad",ROOT/"statistics/eccentric","broad","scaled"),
        ("2025   Calibrated trees",ROOT/"backtest/scores-2025","cal_plain","cal_enhanced"),
        ("2023   Calibrated trees",ROOT/"backtest/scores-2023","cal_plain","cal_enhanced")]:
        for r in load(folder/"intervals.csv"):
            if r["reference"]==a and r["method"]==b:
                data.append(dict(r,label=label))
    fig,axes=plt.subplots(1,2,figsize=(11.6,4.4),layout="constrained")
    labels=list(dict.fromkeys(r["label"] for r in data))
    for ax,k,title in zip(axes,("loss","coverage"),("Change in pinball loss (km)","Change in coverage (percentage points)")):
        ax.axvline(0,color="#515d67",ls="--",lw=1)
        for j,(unit,c,name) in enumerate([("launch","#35588c","Launches"),
                  ("crossed40","#008572","Launches and 40-day blocks"),
                  ("crossed80","#b44e18","Launches and 80-day blocks")]):
            for i,label in enumerate(labels):
                r=next(r for r in data if r["label"]==label and r["metric"]==k and r["unit"]==unit)
                y=i+(j-1)*.17
                v,lo,hi=[float(r[t])*(100 if k=="coverage" else 1) for t in ("estimate","lower","upper")]
                ax.hlines(y,lo,hi,color=c,lw=2)
                ax.scatter(v,y,color=c,s=28,label=name if i==0 else None)
        ax.set_yticks(range(3),labels if k=="loss" else [""]*3)
        ax.set_ylim(2.55,-.5)
        ax.set_title(title,fontsize=11)
        ax.spines[["top","right","left"]].set_visible(False)
        ax.grid(axis="x",alpha=.15)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=3,frameon=False)
    fig.suptitle("Six eccentric launches   |   Paired estimates and 95% bootstrap ranges",fontsize=13)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("intervals."+ext),dpi=160)
    return data


def main():
    paths=[Path(__file__)]
    for p in (ROOT/"inputs.json",ROOT/"meteor.json",ROOT/"scores/complete.json",ROOT/"statistics/complete.json",
              ROOT/"backtest/zip.json",ROOT/"backtest/scores-2023/complete.json",
              ROOT/"backtest/scores-2025/complete.json",ROOT/"transfer/inputs.json",OLD/"broad/external/complete.json"):
        verify(p)
        paths.append(p)
    tables=policy()
    tables["plot-data"]=plot(paths)
    groups=[]
    rows=load(ROOT/"scores/summary.csv")
    for g in GROUPS:
        for m in ("broad","enhanced","scaled","blend"):
            b=[r for r in rows if r["group"]==g and r["method"]==m and r["scope"]=="primary"]
            groups.append(dict(group=g,method=m,n=int(sum(col(b,"n"))),
                 **{k:col(b,k).mean() for k in ("coverage","minimum","radius","loss")}))
    tables["groups"]=groups
    for name,table in tables.items():
        p=ROOT/(name+".csv")
        save_csv(p,table)
        paths.append(p)
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H24f Paired figure, 28-group conditional policy and final evidence receipts verified.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()

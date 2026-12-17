"""Paired uncertainty comparisons with identical row sets and launch weighting."""
from collections import defaultdict
import sys
import numpy as np
from research.h23 import ROOT,OLD,STARTS,FOLDS,Path,load,read,save_csv,digest,verify,seal,log
from research.h18 import col
from research.h22_audit import key

METHODS=("full","simple","sparse","spread","balanced","matched","uniform","pool","selective")


def stats(y,x):
    assert np.isfinite(x).all() and (x>0).all()
    return dict(n=len(y),coverage=np.mean(y<=x),radius=x.mean(),median=np.median(x),
                loss=np.maximum(.9*(y-x),.1*(x-y)).mean(),excess=np.maximum(y-x,0).mean())


def summarize(rows):
    return dict(**{k:np.mean([r[k] for r in rows]) for k in
                ("coverage","radius","median","loss","excess","minimum","gap")},
                worst=min(r["minimum"] for r in rows),
                **{k:sum(r[k] for r in rows) for k in ("n","low","windows")})


def score(rows,meta,methods,tables,nmembers):
    for start in STARTS:
        b=[r for r in rows if int(r["start"])==start]
        d,y=col(b,"day"),col(b,"error")
        dates=list(range(start,start+320,40))
        assert set(d)<=set(dates)
        for t in dates:
            tables["availability"].append(dict(**meta,start=start,day=t,members=nmembers,matched=sum(d==t)))
        if not len(b):
            continue
        primary=start in STARTS[:4]
        for name in methods:
            x=col(b,name)
            info=dict(**meta,start=start,method=name)
            wins=[]
            for t in dates:
                idx=d==t
                if idx.any():
                    wins.append(dict(**info,day=t,**stats(y[idx],x[idx])))
            tables["windows"].extend(wins)
            for scope,mask in ([("primary",d>0),("late",d>280)] if primary else
                               [("diagnostic",d>0),("failure",np.isin(d,[122,317]))]):
                if mask.any():
                    rates=[w["coverage"] for w in wins if w["day"] in d[mask]]
                    val=stats(y[mask],x[mask])
                    tables["summary"].append(dict(**info,scope=scope,**val,
                        minimum=min(rates),gap=abs(val["coverage"]-.90),windows=len(rates),
                        low=sum(v<.8 for v in rates)))


def aggregate(tables):
    sets=defaultdict(list)
    for r in tables["summary"]:
        for unit in ("all",r["pool"]):
            sets[unit,r["scope"],r["method"]].append(r)
    macro,omit=[],[]
    for (unit,scope,m),b in sets.items():
        meta=dict(unit=unit,scope=scope,method=m)
        macro.append(dict(**meta,**summarize(b)))
        if unit=="all" and scope=="primary":
            for g in sorted({r["group"] for r in b}):
                omit.append(dict(**meta,removed=g,**summarize([r for r in b if r["group"]!=g])))
    tables.update(macro=macro,omissions=omit)


def main(panel):
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    dest=ROOT/("report-"+panel)
    dest.mkdir(exist_ok=True)
    paths=[ROOT/"inputs.json",Path(__file__)]
    tables=dict(summary=[],windows=[],availability=[])
    familiar={}
    external=panel=="external"
    if not external:
        for name in ("development","shifted"):
            src=OLD/("scores-"+name)
            verify(src/"complete.json")
            paths.append(src/"complete.json")
            familiar.update({key(r):r for r in load(src/"predictions.csv") if int(r["start"]) in STARTS})
    for f in (("external",) if external else FOLDS[:-1]):
        path=ROOT/f/"complete.json"
        verify(path)
        paths.append(path)
    for s in load(ROOT/"split.csv"):
        if (s["fold"]=="external")!=external:
            continue
        g=s["group"]
        p=ROOT/s["fold"]/g
        verify(p.with_suffix(".json"))
        paths.append(p.with_suffix(".json"))
        rows=load(p.with_suffix(".csv"))
        if not external:
            for r in rows:
                ref=familiar.pop(key(r))
                np.testing.assert_allclose(float(r["error"]),float(ref["error"]),atol=1e-8,rtol=1e-11)
                r["familiar"]=ref["learned"]
        score(rows,dict(group=g,pool=s["pool"],fold=s["fold"]),
              METHODS if external else (*METHODS,"familiar"),tables,int(s["members"]))
    assert not familiar
    aggregate(tables)
    for name,data in tables.items():
        p=dest/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23 {panel} report sealed. {sum(r['matched'] for r in tables['availability'])} matches, "
        f"{sum(r['matched']==0 for r in tables['availability'])} empty windows.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["folds"],["external"]):
        raise ValueError("Use folds or external with assertions")
    main(sys.argv[1])

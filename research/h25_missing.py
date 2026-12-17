"""Separate two-day matching diagnostic. No change to model inputs for existing rows."""
from collections import defaultdict
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h22_transfer
from research.h25_features import (ROOT,load,read,verify,Path,save_csv,digest,seal,log,raw,
                               h12,DAY,nearest,key,col,enrich,FOCUS)
from research.h24_data import STARTS,prefix
from research.h25_report import bundle,score
from research.h25_pool import pooled,adjustment,SPLIT
from research.h12_report import Satrec
from research.rolling_sgp4 import predict


def relaxed(times,t,tol):
    return nearest(times,t,2*DAY if tol==DAY else tol)


def main(year):
    src=ROOT/"pool"/str(year)
    verify(src/"complete.json")
    dest=ROOT/"missing"/str(year)
    dest.mkdir(exist_ok=True,parents=True)
    inputs=[Path(__file__),src/"complete.json",ROOT/"audit.json"]
    ref={key(r):r for r in load(src/"predictions.csv") if r["group"] in FOCUS and int(r["start"]) in STARTS[:4]}
    availability={(r["group"],int(r["day"])):int(r["eligible"]) for r in load(ROOT/"availability.csv")
                  if int(r["year"])==year}
    tables=dict(added=[],windows=[],summary=[])
    for g in FOCUS:
        folder=raw(year,g)
        with patch.object(h12,"OUT",folder):
            tracks=h12.tracks(year)
        models=bundle(year-1,g)
        ids=[r["id"] for r in load(folder/"members.csv") if r["group"]==g]
        factor=adjustment(ROOT/"fit"/str(year-1)/SPLIT[g])
        for s in STARTS[:4]:
            with patch.object(h22_transfer,"nearest",relaxed):
                rows=[r for k in ids for r in h22_transfer.timed(tracks[k],g,k,s,year) if r["ecc"]>.1]
            for r in rows:
                tr=tracks[r["id"]]
                times=np.array(sorted(t for t in tr if t<=r["origin"]))
                r.update(prefix(times,[Satrec.twoline2rv(*tr[t][:2]) for t in times]))
            enrich(rows,tracks)
            preds=score(rows,models)
            preds["pool_raw"]=pooled(preds["h24"],preds["phase"],preds["joint"])
            preds["pool_budget"]=factor*preds["pool_raw"]
            matched=[]
            for i,r in enumerate(rows):
                if key(r) in ref:
                    old=ref.pop(key(r))
                    np.testing.assert_allclose([r["error"],*[v[i] for v in preds.values()]],
                              [float(old[k]) for k in ("error",*preds)],rtol=1e-10)
                    matched.append(True)
                else:
                    matched.append(False)
                    tr=tracks[r["id"]]
                    t=r["origin"]
                    u=min(sorted(tr),key=lambda v:abs(v-t-30*DAY))
                    assert DAY<abs(u-t-30*DAY)<=2*DAY
                    sat,y=[Satrec.twoline2rv(*tr[v][:2]) for v in (t,u)]
                    assert abs(r["error"]-np.linalg.norm(predict(sat,y)[:3]-predict(y,y)[:3]))<1e-7
                    tables["added"].append(dict(group=g,id=r["id"],day=r["day"],start=s,
                        origin=t,epoch=u,error=r["error"],**{k:v[i] for k,v in preds.items()}))
            y,d=col(rows,"error"),col(rows,"day")
            matched=np.array(matched)
            for m,x in preds.items():
                for day in range(s,s+320,40):
                    hits=(y<=x)
                    eligible=availability[g,day]
                    a=(d==day)&matched
                    b=d==day
                    assert a.sum()<=b.sum()<=eligible
                    tables["windows"].append(dict(group=g,start=s,day=day,method=m,
                       eligible=eligible,n=a.sum(),expanded=b.sum(),hits=hits[a].sum(),
                       expanded_hits=hits[b].sum(),lower=hits[a].sum()/eligible,
                       upper=(hits[a].sum()+eligible-a.sum())/eligible))
        for m in preds:
            b=[r for r in tables["windows"] if r["group"]==g and r["method"]==m]
            sums={k:sum(r[k] for r in b) for k in ("eligible","n","expanded","hits","expanded_hits")}
            def avg(num,den):
                return np.mean([sum(r[num] for r in b if r["start"]==s)/sum(r[den] for r in b if r["start"]==s)
                                 for s in STARTS[:4]])
            tables["summary"].append(dict(group=g,method=m,**sums,coverage=avg("hits","n"),
                extended=avg("expanded_hits","expanded"),lower=avg("hits","eligible"),
                upper=1-avg("n","eligible")+avg("hits","eligible")))
    assert not ref
    for k,v in tables.items():
        p=dest/(k+".csv")
        save_csv(p,v)
        inputs.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in inputs})
    log(f"H25d {year} ±2-day sensitivity added {len(tables['added'])} pairs, all earlier radii reproduced.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["2023"],["2025"]):
        raise ValueError("Use 2023 or 2025")
    with threadpool_limits(limits=1):
        main(int(sys.argv[1]))

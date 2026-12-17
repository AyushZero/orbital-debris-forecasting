"""Fixed-horizon, prefix-only drag and hindcast diagnostics."""
from bisect import bisect_right
from collections import defaultdict
from unittest.mock import patch
import numpy as np
from sgp4.api import Satrec
from research.rolling_sgp4 import predict,clone,nearest
from research.h22_audit import (ROOT,INITIAL,SHIFT,SOURCES,read,load,save_csv,h12,
                                verify,digest,seal,Path,col,key)
from research.h18 import log

DAY=86400


def history(track,rows):
    times=np.array(sorted(track))
    sats=[Satrec.twoline2rv(*track[t][:2]) for t in times]
    for r in rows:
        t=float(r["origin"])
        i=bisect_right(times,t)-1
        assert i>=0 and times[i]==t
        s=sats[i]
        assert np.isclose(float(r["bstar"]),s.bstar,atol=1e-14,rtol=0)
        prefix=np.searchsorted(times,t-28*DAY)
        b=np.array([v.bstar for v in sats[prefix:i+1]])
        med=np.median(b)
        scale=abs(med)+np.median(abs(b-med))+1e-7
        info=dict(group=r["event"],id=r["id"],day=r["day"],origin=t,
                  rev28=(s.bstar-med)/scale,span28=(t-times[prefix])/DAY)
        now=predict(s,s)
        for lag,tol in ((7,1.5),(30,3)):
            j=nearest(times[:i],t-lag*DAY,tol*DAY)
            prior=predict(sats[j],s) if j is not None else None
            err=np.linalg.norm(prior[:3]-now[:3]) if prior is not None else np.nan
            if lag==30:
                assert np.isfinite(err)==bool(int(r["has_hind"]))
                if np.isfinite(err):
                    np.testing.assert_allclose(err,float(r["hind_error"]),atol=1e-7)
            # Local derivative from a small positive B-star perturbation.
            mismatch=np.nan
            if prior is not None:
                step=scale*.01
                shifted=predict(clone(sats[j],sats[j].bstar+step),s)
                if shifted is not None:
                    v=shifted[:3]-prior[:3]
                    if v@v>1e-10:
                        inferred=sats[j].bstar+step*((now[:3]-prior[:3])@v)/(v@v)
                        mismatch=(s.bstar-inferred)/scale
            info["err"+str(lag)]=err
            info["delta"+str(lag)]=mismatch
        yield info


def extract(rows,tracks):
    batches=defaultdict(list)
    for r in rows:
        batches[r["id"]].append(r)
    return [v for k,b in batches.items() for v in history(tracks[k],b)]


def cache(dest,src,c,folders,year=2025):
    dest.mkdir(exist_ok=True,parents=True)
    receipt=dest/(c+".json")
    if receipt.exists():
        verify(receipt)
        return
    paths=[Path(__file__),Path("research/rolling_sgp4.py"),Path("research/sgp4_states.py"),
           src/str(year)/"elements.csv",src/"selected.json"]
    rows=[]
    for f in folders:
        for g in read(src/"selected.json")["groups"]:
            p=f/str(year)/(g+".csv")
            assert digest(p)==read(p.with_name(g+"-scores.json"))["table"]
            paths.append(p)
            rows.extend(r for r in load(p) if r["status"]=="ok")
    with patch.object(h12,"OUT",src):
        data=extract(rows,h12.tracks(year))
    assert len(rows)==len(set(map(key,data)))
    path=dest/(c+".csv")
    save_csv(path,data)
    paths.append(path)
    seal(receipt,{p.as_posix():digest(p) for p in paths})
    log(f"H22 history {dest}/{c} verified {len(data)} prefix rows.")


def main():
    verify(ROOT/"audit.json")
    allrows=[]
    for c,src in SOURCES.items():
        dest=ROOT/"history"
        cache(dest,src,c,[INITIAL/c,SHIFT/c])
        allrows.extend(load(dest/(c+".csv")))
    summaries=[]
    for g in ("all","titan65","meteor8"):
        rows=[r for r in allrows if g=="all" or g==r["group"]]
        for d in [0,*sorted(set(map(int,col(rows,"day"))))]:
            batch=[r for r in rows if (int(r["day"])==d if d else int(r["day"]) not in (122,317))]
            stats={}
            for k in ("rev28","err7","delta7","delta30"):
                x=col(batch,k)
                stats[k]=np.nanmedian(x) if np.isfinite(x).any() else ""
                stats["n_"+k]=np.isfinite(x).sum()
            summaries.append(dict(group=g,day=d,**stats))
    save_csv(ROOT/"history-summary.csv",summaries)


if __name__=="__main__":
    main()

"""Cache fixed-clock and past-only features, separately from endpoint errors."""
from unittest.mock import patch
from collections import Counter
import sys
import numpy as np
from research.h24_audit import (ROOT,OLD,Path,source,h12,load,read,digest,seal,verify,
            save_csv,log,Satrec,predict,nearest,DAY,timed,GROUPS,rtn)

STARTS=(24,34,44,49,28,38,37,42)
TRAIN=tuple(range(35,71,5))


def vector(s,t):
    code,r,_=s.sgp4(t.jdsatepoch+30,t.jdsatepochF)
    return None if code or not np.isfinite(r).all() else np.asarray(r)


def prefix(times,sats):
    """Only elements through the origin are passed into this function."""
    t=times[-1]
    s=sats[-1]
    out={}
    for lag,tol in ((7,1.5),(14,2),(30,3)):
        errors,along=[],[]
        used=set()
        for shift in (0,7,14,21,28,42,56):
            i=nearest(times,t-shift*DAY,2*DAY)
            if i is None or i==0:
                continue
            j=nearest(times[:i],times[i]-lag*DAY,tol*DAY)
            if j is None or (j,i) in used:
                continue
            used.add((j,i))
            old,now=predict(sats[j],sats[i]),predict(sats[i],sats[i])
            if old is None or now is None:
                continue
            d=rtn(old,now)
            errors.append(np.linalg.norm(d))
            along.append(d[1])
        out[f"n{lag}"]=len(errors)
        out[f"med{lag}"]=np.median(errors) if errors else np.nan
        out[f"q{lag}"]=np.quantile(errors,.8) if errors else np.nan
        out[f"bias{lag}"]=np.median(along) if along else np.nan
    ref=vector(s,s)
    start=np.searchsorted(times,t-14*DAY)
    diffs=[]
    if ref is not None:
        for prior in sats[max(start,len(sats)-8):-1]:
            r=vector(prior,s)
            if r is not None:
                diffs.append(np.linalg.norm(r-ref))
    out["disagreement"]=np.median(diffs) if diffs else np.nan
    out["upper"]=max(diffs) if diffs else np.nan
    out["updates"]=len(times)-start
    out["gap"]=max(np.diff(times[start:]))/DAY
    out["period"]=2*np.pi/s.no_kozai
    return out


def collect(track,g,k,year):
    starts=TRAIN if year==2024 else STARTS
    rows=[r for start in starts for r in timed(track,g,k,start,year)
          if (year==2025 or r["day"]<=325) and float(r["ecc"])>.1]
    if not rows:
        return []
    times=np.array(sorted(track))
    sats=[Satrec.twoline2rv(*track[t][:2]) for t in times]
    for r in rows:
        t=r["origin"]
        i=np.searchsorted(times,t,side="right")
        assert times[i-1]==t
        r.update(prefix(times[:i],sats[:i]))
        r["epoch"]=times[nearest(times,t+30*DAY,DAY)]
        assert 29*DAY<=r["epoch"]-t<=31*DAY
        r["start"]=next(s for s in starts if r["day"] in range(s,s+320,40))
    return rows


def main(year):
    verify(ROOT/"inputs.json")
    verify(OLD/"split.json")
    dest=ROOT/str(year)
    dest.mkdir(exist_ok=True)
    split=load(OLD/"split.csv")
    for pool in ("H12","H13","H14","H15"):
        src=source(pool)
        members=load(src/"members.csv")
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(year)
        for item in split:
            g=item["group"]
            if item["pool"]!=pool or g not in GROUPS:
                continue
            path=dest/(g+".csv")
            receipt=path.with_suffix(".json")
            if receipt.exists():
                verify(receipt)
                continue
            ids=[r["id"] for r in members if r["group"]==g]
            rows=[r for k in ids for r in collect(tracks[k],g,k,year)]
            assert rows and len(rows)==len({(r["id"],r["day"]) for r in rows})
            save_csv(path,rows)
            availability=dest/(g+"-availability.csv")
            counts=Counter(r["day"] for r in rows)
            days=range(35,326,5) if year==2024 else sorted(s+j for s in STARTS for j in range(0,320,40))
            save_csv(availability,[dict(day=d,members=len(ids),matched=counts[d]) for d in days])
            seal(receipt,{p.as_posix():digest(p) for p in (path,availability,src/str(year)/"elements.csv")})
            log(f"H24d {year} {g} prefix features saved, {len(rows)} matches.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["2024"],["2025"]):
        raise ValueError("Use 2024 or 2025 with assertions")
    main(int(sys.argv[1]))

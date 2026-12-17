"""Build an immutable, diagnostic-only matched and bracketed reference panel."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from unittest.mock import patch
import sys
import numpy as np
from research.h25_audit import (ROOT as OLD,OLD as H24,H23,GROUPS,raw,h12,load,read,verify,
    seal,digest,save_csv,log,Path,Satrec,DAY,key,STARTS,SPLIT)

ROOT=Path("results/h26-v1")
YEARS=(2023,2024,2025)
METHODS=("h24","joint","pool_raw","pool_budget")
SECTORS=("perigee","outbound","apogee","inbound")
DAYS={s+j:s for s in STARTS[:4] for j in range(0,320,40)}


def pred_dir(year):
    if year==2026:
        return OLD/"transfer"
    return OLD/"bridge" if year==2024 else OLD/"pool"/str(year)


def source(year,g):
    return H24/"transfer" if year==2026 else raw(year,g)


def freeze():
    ROOT.mkdir(exist_ok=True)
    paths=[Path(__file__),Path("H26_PROTOCOL.md"),OLD/"complete.json",Path("research/h25_audit.py")]
    verify(OLD/"complete.json")
    for y in YEARS:
        folder=pred_dir(y)
        verify(folder/"complete.json")
        paths.extend([folder/"complete.json",folder/"predictions.csv"])
        for g in GROUPS:
            src=source(y,g)
            paths.extend([src/"members.csv",src/str(y)/"extract.json",src/str(y)/"elements.csv"])
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
    log("H26b Protocol, clocks, phase bins, sources and prior outputs frozen. Run h26 2023, 2024, 2025.")


def state(s,jd,fr):
    code,r,v=s.sgp4(jd,fr)
    a=np.array([*r,*v])
    return a if not code and np.isfinite(a).all() else None


def sector(x,mu):
    r,v=x[:3],x[3:]
    norm=np.linalg.norm(r)
    a=1/(2/norm-(v@v)/mu)
    if a<=0:
        return "unknown"
    # e cos E and e sin E yield the osculating mean anomaly E - e sin E.
    c=1-norm/a
    s=(r@v)/np.sqrt(mu*a)
    if np.hypot(c,s)<1e-8 or np.hypot(c,s)>=1:
        return "unknown"
    angle=np.degrees(np.arctan2(s,c)-s)
    return SECTORS[int(((angle+45)%360)//90)]


def brackets(times,t):
    i=bisect_left(times,t)
    j=bisect_right(times,t)
    left=times[i-1] if i else None
    right=times[j] if j<len(times) else None
    if i<j:
        return t,left,right
    near=min((u for u in (left,right) if u is not None),key=lambda u:abs(u-t),default=None)
    return near,left,right


def proxies(x,l,r,a,b):
    if min(a,b)<=0:
        raise ValueError("Strictly bracketing epochs required")
    norm=np.linalg.norm
    return dict(left=norm(x-l),right=norm(x-r),separation=norm(l-r),
        midpoint=norm(x-(l+r)/2),fixed=norm(x-(b*l+a*r)/(a+b)))


def panel(track,k,g,year,expected):
    times=sorted(track)
    cache={}
    def sat(t):
        if t not in cache:
            cache[t]=Satrec.twoline2rv(*track[t][:2])
        return cache[t]
    for d,start in DAYS.items():
        cutoff=h12.utc(year)+d*DAY
        i=bisect_right(times,cutoff)-1
        row=dict(group=g,id=k,year=year,start=start,day=d,status="absent",eligible=0,
            sector="",matched=0,exact=0,valid_pair=0,limit="",origin="",target="",near_epoch="",
            left_epoch="",right_epoch="",lag_h="",left_h="",right_h="",near_sector="",
            speed="",near_speed="",original="",near_fixed="",left="",right="",separation="",
            midpoint="",fixed="",**{m:"" for m in METHODS})
        if i<0 or times[i]<cutoff-3*DAY:
            row["status"]="stale" if times else "absent"
        elif i<2 or times[i-2]<times[i]-14*DAY:
            row["status"]="short"
        elif sat(times[i]).ecco<=.1:
            row["status"]="other_geometry"
        else:
            t=times[i]
            s=sat(t)
            u=t+30*DAY
            jd,fr=s.jdsatepoch+30,s.jdsatepochF
            x=state(s,jd,fr)
            z,l,r=brackets(times,u)
            a=(u-l)/3600 if l is not None else np.inf
            b=(r-u)/3600 if r is not None else np.inf
            row.update(eligible=1,origin=t,target=u,near_epoch=z,left_epoch=l,right_epoch=r,
                       lag_h=(z-u)/3600,left_h=a,right_h=b,limit=max(a,b),exact=int(z==u),
                       sector=sector(x,s.mu) if x is not None else "unknown",
                       speed=np.linalg.norm(x[3:]) if x is not None else "")
            ref=expected.pop((g,k,d),None)
            if abs(z-u)<=DAY:
                y=sat(z)
                p=state(s,y.jdsatepoch,y.jdsatepochF)
                q=state(y,y.jdsatepoch,y.jdsatepochF)
                if p is not None and q is not None and state(s,s.jdsatepoch,s.jdsatepochF) is not None:
                    error=np.linalg.norm(p[:3]-q[:3])
                    assert ref is not None and abs(error-float(ref["error"]))<1e-7,(g,k,d,error)
                    row.update(matched=1,original=error,near_sector=sector(p,s.mu),
                               near_speed=np.linalg.norm(p[3:]),**{m:float(ref[m]) for m in METHODS})
                near=state(y,jd,fr)
                if x is not None and near is not None:
                    row["near_fixed"]=np.linalg.norm(x[:3]-near[:3])
            assert row["matched"]==int(ref is not None)
            if x is None:
                row["status"]="forecast_failed"
            elif z==u:
                row["status"]="exact_hit"
            elif max(a,b)>48:
                row["status"]="no_close_pair"
            else:
                before,after=state(sat(l),jd,fr),state(sat(r),jd,fr)
                if before is None or after is None:
                    row["status"]="reference_failed"
                else:
                    row.update(status="pair",valid_pair=1,**proxies(x[:3],before[:3],after[:3],a,b))
        yield row


def build(year):
    verify(ROOT/"inputs.json")
    dst=ROOT/str(year)
    dst.mkdir(exist_ok=True)
    folder=pred_dir(year)
    verify(folder/"complete.json")
    paths=[ROOT/"inputs.json",folder/"complete.json",folder/"predictions.csv"]
    refs=defaultdict(dict)
    for r in load(folder/"predictions.csv"):
        if int(r["start"]) in STARTS[:4]:
            assert key(r) not in refs[r["group"]]
            refs[r["group"]][key(r)]=r
    counts=[]
    for g in GROUPS:
        src=source(year,g)
        p=dst/(g+".csv")
        receipt=p.with_suffix(".json")
        if not receipt.exists():
            ids=[m["id"] for m in load(src/"members.csv") if m["group"]==g]
            with patch.object(h12,"OUT",src):
                tracks=h12.tracks(year)
            rows=[r for k in ids for r in panel(tracks[k],k,g,year,refs[g])]
            assert not refs[g] and len(rows)==len(ids)*32
            save_csv(p,rows)
            seal(receipt,{v.as_posix():digest(v) for v in [p,src/"members.csv",src/str(year)/"elements.csv",*paths[:3]]})
            log(f"H26c {year} {g} replayed {sum(r['matched'] for r in rows)} H25 labels and cached brackets.")
        verify(receipt)
        paths.append(receipt)
        counts.extend(dict(group=g,status=s,n=n) for s,n in sorted(Counter(r["status"] for r in load(p)).items()))
    save_csv(dst/"counts.csv",counts)
    paths.append(dst/"counts.csv")
    seal(dst/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H26c {year} panel and availability receipts complete.")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ("freeze","2023","2024","2025"):
        raise ValueError("Use freeze, 2023, 2024 or 2025 with assertions enabled.")
    freeze() if sys.argv[1]=="freeze" else build(int(sys.argv[1]))

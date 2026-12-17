"""Audit four archives and checkpoint each group-year separately."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from concurrent.futures import ProcessPoolExecutor
import math
import numpy as np
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from sgp4.io import compute_checksum
from research.calendar_extract import OUT,MEMBERS,YEARS,digest,log,load,seal,Path
from research.confirm_inventory import GROUPS,DAY,save
from research.catalogue_reference import save_csv
from research.rolling_sgp4 import inputs,nearest,predict,read,CLEAN

DAYS=range(40,321,40)


def checksum(a):
    if len(a)==68 or not a[68].strip(): return "absent"
    return "ok" if a[68]==str(compute_checksum(a)) else "bad"


def parse(a,b):
    assert a[2:7]==b[2:7] and a.startswith("1 ") and b.startswith("2 ")
    ck=(checksum(a),checksum(b))
    if "bad" in ck: return None,"bad_checksum"
    try:
        s=Satrec.twoline2rv(a,b)
        epoch=sat_epoch_datetime(s).timestamp()
        bst=a[53:61]
        drag=float(bst[0].strip()+"."+bst[1:6].replace(" ","0")+"e"+bst[6:])
        nums=(s.a,s.ecco,s.inclo,s.argpo,s.nodeo,s.mo,s.no_kozai,s.bstar)
        if (s.satnum!=int(a[2:7]) or not all(map(math.isfinite,nums)) or not 0<=s.ecco<1
            or not math.isclose(drag,s.bstar,abs_tol=1e-15)
            or not math.isclose(float(b[52:63]),s.no_kozai*720/math.pi) or s.no_kozai<=0):
            raise ValueError("Invalid mean elements")
    except (ValueError,OverflowError):
        return None,"invalid_fields"
    return epoch,"absent" if "absent" in ck else "ok"


def sample(year,g,k,records,start,weather):
    t=np.array(sorted(records))
    sats=[Satrec.twoline2rv(*records[u][:2]) for u in t]
    for d in DAYS:
        cutoff=start+d*DAY
        i=int(np.searchsorted(t,cutoff,side="right"))-1
        row=dict(year=year,event=g,id=k,day=d,status="absent" if not len(t) else "stale")
        if i>=0 and t[i]>=cutoff-3*DAY:
            row.update(status="short",origin=t[i],age=(cutoff-t[i])/DAY)
            if i>=2 and t[i-2]>=t[i]-14*DAY:
                s=sats[i]
                lo=np.searchsorted(t,t[i]-14*DAY)
                row.update(status="missing",checks=records[t[i]][2],ecc=s.ecco,
                    perigee=(s.a*(1-s.ecco)-1)*s.radiusearthkm,
                    max_gap=max(np.diff(t[lo:i+1]))/DAY,nobs=i-lo+1)
                j=nearest(t,t[i]+30*DAY,DAY)
                if j is not None:
                    row.update(epoch=t[j],status="invalid")
                    x=inputs(t[:i+1],sats[:i+1],i,sats[j],weather)
                    y=predict(sats[j],sats[j])
                    if x is not None and y is not None:
                        state,feat=x
                        row.update(status="ok",**feat,**{"base_"+n:v for n,v in zip("xyzuvw",state)},
                                   **{"truth_"+n:v for n,v in zip("xyz",y[:3])})
        yield row


def prepare(year):
    folder=OUT/str(year)
    src=folder/"pairs.txt"
    assert read(folder/"extracted.json")["hash"]==digest(src)
    paths=[src,MEMBERS,Path("CALENDAR_PROTOCOL.md"),Path(__file__),Path("research/rolling_sgp4.py"),
           Path("research/sgp4_states.py"),Path("research/phase_ml.py"),CLEAN/"weather.json"]
    seal(folder/"data-inputs-v2.json",{p.as_posix():digest(p) for p in paths})
    stamp=folder/"data.json"
    if stamp.exists():
        for g,h in read(stamp)["groups"].items():
            assert digest(folder/(g+".csv"))==h
        return year,read(stamp)
    weather=read(CLEAN/"weather.json")
    groups={r["id"]:r["group"] for r in load(MEMBERS)}
    end={r["id"]:datetime.fromisoformat(r["decay"][:10]).replace(tzinfo=timezone.utc).timestamp()+DAY
         for r in load(MEMBERS) if r["decay"]}
    start,stop=[datetime(y,1,1,tzinfo=timezone.utc).timestamp() for y in (year,year+1)]
    tracks=defaultdict(dict)
    audit=Counter()
    with src.open() as f:
        for line in f:
            a,b=line.rstrip("\n"),next(f).rstrip("\n")
            k=a[2:7]
            t,flag=parse(a,b)
            audit["total"]+=1
            if t is None: audit[flag]+=1
            elif t<start or t>=stop: audit["outside_year"]+=1
            elif t>=end.get(k,stop): audit["after_decay"]+=1
            elif t in tracks[k]: audit["duplicate"]+=1
            else:
                tracks[k][t]=(a,b,flag)
                audit["kept_"+flag]+=1
    assert audit["total"]==read(folder/"extracted.json")["selected"]
    assert sum(audit.values())==2*audit["total"]
    hashes={}
    for g in GROUPS:
        if year<2020 and g=="fregat": continue
        path=folder/(g+".csv")
        if not path.exists():
            table=[row for k,v in groups.items() if v==g for row in sample(year,g,k,tracks[k],start,weather)]
            save_csv(path,table)
        hashes[g]=digest(path)
    seal(stamp,dict(groups=hashes,audit=dict(audit)))
    return year,read(stamp)


def main():
    summary=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for year,cfg in pool.map(prepare,YEARS):
            log(f"H09d {year} audit {cfg['audit']}. Resume python -m research.calendar_data.")
            for g in cfg["groups"]:
                rows=load(OUT/str(year)/(g+".csv"))
                valid=[r for r in rows if r["status"]=="ok"]
                c=Counter(r["status"] for r in rows)
                summary.append(dict(year=year,event=g,ids=len({r["id"] for r in valid}),
                    **{k:c[k] for k in ("absent","stale","short","missing","invalid","ok")},
                    origin_no_checksum=sum(r["checks"]=="absent" for r in valid)))
    save(OUT/"coverage.csv",summary)
    seal(OUT/"prepared.json",dict(coverage=digest(OUT/"coverage.csv"),groups=len(summary)))


if __name__=="__main__":
    main()

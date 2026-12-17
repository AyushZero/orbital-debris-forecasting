"""Summarize matched H21 rows and missingness without using future weather."""
from collections import Counter,defaultdict
import numpy as np
from research.h21 import SOURCES,Path,verify,load,read,save_csv,digest,seal,h12,col
from research.h21_gate import DEST as SHIFT
from research.h21_diagnostics import DEST as DIAG
from research.h21 import ROOT as INITIAL

ROOT = Path("results/h22-v1")


def signals(rows):
    b,m,s,drift,age,h,avail = [col(rows,k) for k in
        ("bstar","median_b","mad_b","drift_b","age","hind_error","has_hind")]
    scale = abs(m)+s+1e-7
    assert np.all((age>=0)&(age<=3))
    return dict(age=age,revision=(b-m)/scale,absolute=abs(b-m)/scale,
                drift=drift/scale,dispersion=s/scale,hind_km=np.where(avail,h,np.nan))


def describe(rows):
    sig = signals(rows)
    y,x = col(rows,"error"),col(rows,"bounded")
    return dict(n=len(y),coverage=np.mean(y<=x),ratio=np.median(y/x),
                available=int(np.isfinite(sig["hind_km"]).sum()),
                **{k:np.nanmedian(v) if np.isfinite(v).any() else "" for k,v in sig.items()})


def key(r):
    return r["group"],r["id"],int(r["day"])


def main():
    ROOT.mkdir(exist_ok=True)
    paths = [Path(__file__),DIAG/"complete.json"]
    verify(paths[-1])
    pred = load(DIAG/"predictions.csv")
    ref = {key(r):r for r in pred}
    assert len(ref)==len(pred)
    rows,counts = [],Counter()
    for src in (INITIAL,SHIFT):
        verify(src/"complete.json")
        paths.append(src/"complete.json")
        for c in SOURCES:
            folder = src/c
            verify(folder/"complete.json")
            for g in read(folder/"selected.json")["groups"]:
                for r in load(folder/"2025"/(g+".csv")):
                    day = int(r["day"])
                    counts[g,day,r["status"]]+=1
                    if r["status"]!="ok":
                        continue
                    p = ref.pop((g,r["id"],day))
                    assert float(r["sgp4"])==float(p["error"])
                    age = (h12.utc(2025)+day*86400-float(r["origin"]))/86400
                    assert abs(age-float(r["age"]))<1e-8
                    rows.append(dict(r,**p))
    assert not ref
    buckets = defaultdict(list)
    for r in rows:
        d = int(r["day"])
        for g in ("all",r["group"]):
            buckets[g,d].append(r)
            if d not in (122,317):
                buckets[g,0].append(r)
    windows = [dict(group=g,day=d,**describe(v)) for (g,d),v in sorted(buckets.items())]
    for name,data in (("windows",windows),("availability",[dict(group=g,day=d,status=s,n=n)
            for (g,d,s),n in sorted(counts.items())])):
        p=ROOT/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(ROOT/"audit.json",{p.as_posix():digest(p) for p in paths})


if __name__=="__main__":
    main()

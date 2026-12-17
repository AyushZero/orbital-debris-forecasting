"""Recreate every SGP4 error and prefix network estimate, then aggregate matched comparisons."""
from collections import Counter
import csv
from pathlib import Path
import numpy as np
import torch
from astropy.time import Time
from sgp4.api import Satrec
from debris.prepare import CLEAN,DAY,atomic,transform
from debris.report import read
from debris.run import prefix
from research.transfer_data import root,EVENTS
from research.transfer_score import ALL,PILOT,load_models,summarize
from research.tle_pool import records
from research.catalogue_reference import save_csv,label
from research.adaptation_audit import intervals

DEST=Path("results/transfer-audit")


@torch.no_grad()
def audit(name,nets):
    folder=root(name)
    dest=folder/"frozen"
    done=read(dest/"complete.json")
    ids=read(dest/"manifest.json")["ids"]
    meta=records(folder/"eligibility.csv")
    labels={(m["id"],int(m["horizon"])):m for m in meta if m["status"]=="eligible"}
    assert len(labels)==done["rows"] and {k for k,h in labels}==set(ids)
    config=read(PILOT/"fixed/manifest.json")
    assert set(ids).isdisjoint(read(CLEAN/"index.json"))
    assert max(np.load(CLEAN/f"{k}.npy")[-1,0] for k in config["train"])<EVENTS[name][2]
    origins={k:float(r["origin"]) for (k,h),r in labels.items()}
    sats={}
    with (folder/"elements.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k=r["id"]
            if k in origins and float(r["epoch"])==origins[k]:
                assert k not in sats
                sats[k]=Satrec.twoline2rv(r["one"],r["two"])
    assert set(sats)==set(ids)
    raw=[]
    truth=[]
    expected=[]
    rows=[]
    seen=set()
    for k in ids:
        x=np.load(folder/"tracks"/f"{k}.npy")
        i,features=prefix(x)
        assert x[i,0]==origins[k]
        areas={n:float(net.area(features)[0]) for n,net in nets.items()}
        for r in read(dest/f"{k}.json"):
            key=k,r["days"]
            assert r["id"]==k and key not in seen
            seen.add(key)
            j=label(x,i,r["days"])
            assert j is not None and r["epoch"]==x[j,0]==float(labels[key]["epoch"])
            assert r["origin"]==x[i,0] and r["window_cut"]==int(labels[key]["window_cut"])
            for n,v in areas.items():
                assert abs(v-r[n+"_area"])<1e-12
            for n in ALL:
                if n+"_km" in r:
                    assert np.isfinite(r[n+"_km"]) and r[n+"_km"]>=0
                else:
                    assert r[n+"_status"] not in ("ok","0")
            t=Time(x[j,0],format="unix",scale="utc")
            code,p,v=sats[k].sgp4(t.jd1,t.jd2)
            assert str(code)==r["sgp4_status"]
            if not code:
                raw.append((x[j,0],*p,*v,sats[k].bstar))
                truth.append(x[j,1:4])
                expected.append(r["sgp4_km"])
            rows.append(r)
    assert seen==set(labels)
    np.testing.assert_allclose(np.linalg.norm(transform(raw)[:,1:4]-truth,axis=1)/1000,expected,atol=1e-6,rtol=1e-12)
    saved=records(dest/"scores.csv")
    assert len(saved)==len(rows) and all(all(s[k]==str(v) for k,v in r.items()) for r,s in zip(rows,saved))
    table=summarize(rows)
    published=records(dest/"summary.csv")
    assert len(table)==len(published) and all(all(s[k]==str(v) for k,v in r.items()) for r,s in zip(table,published))
    for summary in table:
        summary["event"]=name
        group=[r for r in rows if r["days"]==summary["days"] and
               (summary["scope"]=="all" or not r["window_cut"]) and all(n+"_km" in r for n in ALL)]
        if not group:
            continue
        a,b=[np.array([r[k+"_km"] for r in group]) for k in ("fixed",summary["model"])]
        low,high=intervals(a,b)
        summary.update(median_change_km=np.median(b)-np.median(a),low=low,high=high)
    return table


def main():
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    DEST.mkdir(exist_ok=True)
    nets=load_models()
    summary=[]
    for n in EVENTS:
        table=audit(n,nets)
        save_csv(DEST/f"{n}.csv",table)
        print(n,"verified",flush=True)
        summary.extend(table)
    save_csv(DEST/"verified.csv",summary)
    atomic(DEST/"complete.json",dict(events=list(EVENTS),rows=len(summary)))


if __name__=="__main__":
    main()

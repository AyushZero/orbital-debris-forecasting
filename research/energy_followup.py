"""Check the frozen energy estimator on later hash ranks in the same event."""
from pathlib import Path
import csv
import numpy as np
import torch
from sgp4.api import Satrec
from debris.prepare import RAW,CLEAN,utc,atomic
from debris.run import prefix,fingerprint
from debris.model import Hybrid
from debris.report import read
from research.extension import score,select
from research.energy_area import daily
from research.catalogue_reference import OUT,save_csv
from research.tle_pool import records
from research.adaptation_audit import intervals

DEST=Path("results/energy-followup")


@torch.no_grad()
def main():
    DEST.mkdir(exist_ok=True)
    pilot=read(Path("results/pilot/cosmos1408/seed0/density/manifest.json"))
    orig=read(Path("results/extension/cosmos1408/n64/manifest.json"))
    excluded=set(pilot["test"]+orig["ids"])
    assert len(excluded)==67
    ids=select(read(CLEAN/"index.json"),"cosmos1408",excluded,64)
    assert len(ids)==64 and excluded.isdisjoint(ids)
    paths=sorted(RAW.glob("gp-annual-*.csv"))
    ref=OUT/"events-30d.csv"
    cfg=dict(ids=ids,hash=fingerprint([Path(__file__),Path("research/energy_area.py"),
        Path("research/extension.py"),*sorted(Path("debris").glob("*.py")),ref,CLEAN/"weather.json",
        *paths,*[CLEAN/f"{k}.npy" for k in ids]]))
    stamp=DEST/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed configuration")
    atomic(stamp,cfg)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    refs={r["id"]:r for r in records(ref)}
    tracks={k:np.load(CLEAN/f"{k}.npy") for k in ids}
    needed={}
    for k,x in tracks.items():
        p=prefix(x)
        if p is not None and not (DEST/f"{k}.json").exists():
            needed[k]=dict.fromkeys(x[:p[0]+1,0])
            assert max(needed[k])==float(refs[k]["origin"])
    if needed:
        for path in paths:
            with path.open(encoding="utf-8-sig",newline="") as f:
                for r in csv.DictReader(f):
                    k=r["NORAD_CAT_ID"]
                    if k in needed:
                        t=utc(r["EPOCH"])
                        if t in needed[k] and needed[k][t] is None:
                            s=Satrec.twoline2rv(r["TLE_LINE1"],r["TLE_LINE2"])
                            assert s.satnum==int(k)
                            needed[k][t]=s
    rows=[]
    for k in ids:
        path=DEST/f"{k}.json"
        if not path.exists():
            r=dict(id=k,status="short_prefix",sgp4_status=refs[k]["status"])
            if k in needed:
                r.update(daily(needed[k],weather))
                r.update(score(tracks[k],weather,{"energy":Hybrid("fixed",reference=r["area"])}))
                if refs[k]["status"]=="ok":
                    assert r["epoch"]==float(refs[k]["epoch"])
                    r["sgp4_km"]=float(refs[k]["error_km"])
            atomic(path,r)
        rows.append(read(path))
        if len(rows)%16==0:
            print(len(rows),flush=True)
    save_csv(DEST/"scores.csv",rows)
    pairs=[r for r in rows if r["status"]=="paired" and "sgp4_km" in r]
    a,b=[np.array([r[k] for r in pairs]) for k in ("sgp4_km","energy_error_km")]
    from collections import Counter
    summary=dict(counts=Counter(r["status"] for r in rows),reference=Counter(r["sgp4_status"] for r in rows),
        pairs=len(pairs),wins=int(sum(b<a)),sgp4=np.median(a),energy=np.median(b),
        delta=np.median(b-a),p90_sgp4=np.quantile(a,.9),p90_energy=np.quantile(b,.9),
        difference_of_medians_interval=intervals(a,b).tolist())
    atomic(DEST/"complete.json",summary)
    print(summary)


if __name__=="__main__":
    main()

"""S22 manifest audit and deterministic within-event replication."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import torch
from research import s13_train as nn
from research.s07_reserve import DEST,EVENT,START
from research.s09_select import PREV,PANELS,exclusions,OUT
from research.s20_fit import o,EXTRA,seal

ROOT = Path("results/s22-v1")
LOCK = ROOT/"lock-v2"


def rank(k):
    return sha256(("S22/v1/"+k).encode()).digest()


def history(k):
    a = np.load(DEST/"tracks"/(k+".npy"),mmap_mode="r")
    # Materialize only the prefix, even for rejected IDs.
    end = a[0,0]+14*o.DAY
    n = 0
    while n<len(a) and a[n,0]<=end:
        n += 1
    return a[:n].copy()


def main():
    LOCK.mkdir(parents=True,exist_ok=True)
    paths = [DEST/"complete.json",OUT/"locked.json",EXTRA/"locked.json",
             Path("results/s10-v1/audit/complete.json"),nn.DATA/"complete.json",
             Path("results/s20-v1/report/complete.json"),Path("results/s21-v1/report/complete.json")]
    for p in paths:
        o.g.verify(p)
    prior,files = exclusions()
    for panel in PANELS:
        f = PREV/panel/"model/choices.csv"
        files.append(f)
        prior.update(r["id"] for r in o.load(f))
    ids = {r["id"] for r in o.read(OUT/"ids.json")}
    assert not prior&ids
    prior.update(ids)
    assert prior==set(o.read(Path("results/s10-v1/audit/blocked.json")))
    prior.update(r["id"] for r in o.load(EXTRA/"selection.csv"))
    assert prior==set(o.read(EXTRA/"blocked.json"))
    for f in (nn.DATA/"split.csv",Path("results/s20-v1/report/changes.csv"),
              Path("results/s21-v1/report/cases.csv")):
        assert {r["id"] for r in o.load(f)}<=prior
        files.append(f)
    hids = set()
    for p in sorted(Path("results").glob("h*-v*/**/members.csv")):
        files.append(p)
        for r in o.load(p):
            hids.add(r["id"])
    source = nn.fold()[0]
    chronology = nn.chronology(source)["short"]
    assert len([r for r in source if r["split"]=="train"])==41
    tracks = {p.stem for p in (DEST/"tracks").glob("*.npy")}
    pool = []
    for k in sorted(tracks-prior-hids,key=rank):
        x = history(k)
        if o.prefix(x) is None or x[-1,0]+31*o.DAY>=START+120*o.DAY:
            continue
        assert x[0,0]>=START
        y = o.elements(torch.tensor(x[-1,1:7])).numpy()
        peri = (y[0]/(1+np.hypot(y[1],y[2]))-o.R)/1000
        pool.append(dict(id=k,cloud=EVENT,origin=x[-1,0],peri=peri,n=len(x)))
    rows = pool[:96]
    assert rows and min(r["origin"] for r in rows)>max(r["origin"][0] for r in source)
    files += [Path(__file__),Path("S22_PROTOCOL.md"),Path("research/s08_run.py"),
              Path("research/energy_area.py"),Path("research/area2_data.py")]
    seal(LOCK/"inputs.json",paths+files)
    audit = dict(tracks=len(tracks),prior=len(tracks&prior),h_overlap=len(tracks&hids),
                 eligible=len(pool),chosen=len(rows),low=int(sum(r["peri"]<445 for r in rows)),
                 source=chronology,earliest=min(r["origin"] for r in rows))
    for key,value in (("audit",audit),("ids",rows),("blocked",sorted(prior|{r["id"] for r in rows}))):
        path = LOCK/(key+".json")
        if path.exists():
            assert o.read(path)==value
        else:
            o.atomic(path,value)
    seal(LOCK/"complete.json",[LOCK/(k+".json") for k in ("inputs","audit","ids","blocked")])
    print(audit)
    o.log(f"S22a locked {len(rows)} new model evaluation IDs from {len(pool)} eligible CZ-6A tracks.")


if __name__=="__main__":
    main()


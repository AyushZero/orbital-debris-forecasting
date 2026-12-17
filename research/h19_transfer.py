"""Freeze the exploratory floor as a companion comparison before 2026 outcomes."""
import sys
from pathlib import Path
import numpy as np
from research.h19 import ROOT, read, load, verify, seal, digest, save_csv, metrics
from research.h19_guard import guarded
from research.h18_transfer import DEST as TRANSFER

DEST = ROOT/"transfer"


def main(action):
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"complete.json")
    guard = ROOT/"guard"
    receipt = read(guard/"complete.json")
    assert receipt["inputs"]==digest(ROOT/"complete.json")
    for name,expected in receipt["tables"].items():
        assert digest(guard/name)==expected
    paths = [ROOT/"complete.json",guard/"complete.json",TRANSFER/"frozen.json"]
    paths.extend([Path(__file__),Path("research/h19_guard.py")])
    if action=="rehearse":
        for start in (30,40):
            rows = load(guard/f"{start}.csv")
            blend,fixed,floor = (np.array([float(r[k]) for r in rows]) for k in ("blend","fixed","floor"))
            np.testing.assert_array_equal(guarded(blend,fixed)["floor"],floor)
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        print("Reproduced all 4,162 cached floor radii exactly.")
        return
    verify(DEST/"inputs.json")
    verify(TRANSFER/"complete.json")
    windows, summary, paths = [], [], []
    groups = [r["group"] for r in load(TRANSFER/"summary.csv") if r["method"]=="blend"]
    for group in groups:
        rows = load(TRANSFER/f"{group}.csv")
        y,blend,fixed,days = (np.array([float(r[k]) for r in rows]) for k in ("error","blend","fixed","day"))
        floor = guarded(blend,fixed)["floor"]
        path = DEST/f"{group}.csv"
        save_csv(path,[dict(**r,floor=floor[i]) for i,r in enumerate(rows)])
        paths.append(path)
        for name,radius in dict(fixed=fixed,blend=blend,floor=floor).items():
            per_day = []
            for day in np.unique(days):
                mask = days==day
                per_day.append(dict(group=group,method=name,day=int(day),**metrics(y[mask],radius[mask])))
            windows.extend(per_day)
            stats = metrics(y,radius)
            summary.append(dict(group=group,method=name,**stats,gap=abs(stats["coverage"]-.9),
                                low=sum(r["coverage"]<.8 for r in per_day),windows=len(per_day),
                                minimum=min(r["coverage"] for r in per_day)))
    macro = []
    for method in ("fixed","blend","floor"):
        subset = [r for r in summary if r["method"]==method]
        keys = ("loss","coverage","gap","minimum","median_km","mean_excess")
        macro.append(dict(method=method,**{k:np.mean([r[k] for r in subset]) for k in keys},
                          low=sum(r["low"] for r in subset),windows=sum(r["windows"] for r in subset)))
    for name,rows in (("summary",summary),("windows",windows),("macro",macro)):
        path = DEST/(name+".csv")
        save_csv(path,rows)
        paths.append(path)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in
         [*paths,DEST/"inputs.json",TRANSFER/"complete.json"]})


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Use rehearse or run with assertions enabled")
    main(sys.argv[1])

"""Frozen original prefixes and a separate synchronized event-day 120 panel."""
import csv
import json
from pathlib import Path

import numpy as np
from debris.prepare import CLEAN, RAW, DAY, DATES, atomic, utc, state
from debris.run import prefix
from research.catalogue_reference import TOLERANCE, save_csv

OUT = Path("results/cloud-bridge-v1")
WINDOWS = dict(sorted({**TOLERANCE, 3: .25, 14: .5}.items()))


def nearest(times, target, tolerance):
    j = int(np.argmin(abs(times-target)))
    return j if abs(times[j]-target) <= tolerance*DAY else None


def collect():
    members = json.loads((CLEAN/"index.json").read_text())
    wanted = {}
    panels = {}
    ledger = []
    for key, cloud in members.items():
        track = np.load(CLEAN/f"{key}.npy")
        t = track[:, 0]
        start = utc(DATES[cloud])
        cutoff = min(start+426*DAY, utc("2023-01-01"))
        common = start+120*DAY
        for panel in ("original", "sync"):
            sync = panel == "sync"
            left = np.searchsorted(t, common-14*DAY) if sync else 0
            stop = np.searchsorted(t, common, side="right") if sync else len(t)
            info = prefix(track[left:stop]) if left < stop else None
            issue = None
            if info is not None:
                i = left+info[0]
                if not sync or common-t[i] <= DAY:
                    issue = common if sync else t[i]
                    hist = t[left:i+1].tolist()
                    wanted.setdefault(key, {}).update(dict.fromkeys(hist))
                    panels[panel,key] = dict(id=key, cloud=cloud, issue=issue,
                                              times=hist, targets={})
            for h,tol in WINDOWS.items():
                row = dict(panel=panel,id=key,cloud=cloud,h=h,status="short_or_stale")
                ledger.append(row)
                if issue is None:
                    continue
                target = issue+h*DAY
                # Limit synchronization of reference TLEs to six hours.
                width = .25 if sync else tol
                j = nearest(t,target,width)
                row.update(issue=issue,origin=t[i],cut=int(target+width*DAY>=cutoff))
                if j is None or j <= i:
                    row.update(status="missing")
                    continue
                row.update(status="matched",epoch=t[j])
                wanted[key][t[j]] = None
                panels[panel,key]["targets"][h] = t[j]
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                k = r["NORAD_CAT_ID"]
                if k not in wanted or r["OBJECT_TYPE"] != "DEBRIS":
                    continue
                epoch = utc(r["EPOCH"])
                if epoch in wanted[k] and wanted[k][epoch] is None and state(r) is not None:
                    wanted[k][epoch] = [r["TLE_LINE1"],r["TLE_LINE2"]]
    for rec in panels.values():
        pairs = wanted[rec["id"]]
        if not all(pairs.values()):
            raise ValueError(rec["id"])
        rec["history"] = [pairs[t] for t in rec["times"]]
        rec["targets"] = {h:[t,pairs[t]] for h,t in rec["targets"].items()}
    OUT.mkdir(exist_ok=True)
    save_csv(OUT/"ledger.csv",ledger)
    for name in ("original","sync"):
        atomic(OUT/f"{name}.json",[r for (p,k),r in panels.items() if p==name])


if __name__ == "__main__":
    collect()

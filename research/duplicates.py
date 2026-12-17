"""Audit numeric TLE conflicts and first/last source-order sensitivity on the 30-day benchmark."""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from astropy.time import Time
from sgp4.api import Satrec

from debris.prepare import RAW, CLEAN, DAY, atomic, utc, transform
from debris.report import read
from research.catalogue_reference import OUT, save_csv


def sat(lines):
    return Satrec.twoline2rv(*lines)


def values(lines):
    x = sat(lines)
    return (x.bstar,x.inclo,x.nodeo,x.ecco,x.argpo,x.mo,x.no_kozai)


def main():
    with (OUT/"events-30d.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["status"]=="ok"]
    wanted = {(r["id"],float(r[field])) for r in rows for field in ("origin","epoch")}
    ids = read(CLEAN/"index.json")
    counts = Counter()
    changed = set()
    final = {}
    seen = {}
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(newline="") as stream:
            for r in csv.DictReader(stream):
                k = r["NORAD_CAT_ID"]
                if k not in ids:
                    continue
                t = utc(r["EPOCH"])
                if r["DECAY_DATE"] and t>=utc(r["DECAY_DATE"])+DAY:
                    continue
                key = k,t
                lines = r["TLE_LINE1"][:69],r["TLE_LINE2"][:69]
                if key in seen:
                    current = values(lines)
                    if seen[key]!=current:
                        counts["different_motion"]+=1
                        changed.add(key)
                    else:
                        counts["same_motion"]+=1
                else:
                    seen[key]=values(lines)
                if key in wanted:
                    final[key]=lines
        print(path.name,dict(counts),flush=True)
    assert sum(counts.values())==read(CLEAN/"counts.json")["duplicate"]
    assert wanted == final.keys()
    times = Time([float(r["epoch"]) for r in rows],format="unix",scale="utc")
    candidates,raw = [],[]
    failures = []
    for row,jd,frac in zip(rows,times.jd1,times.jd2):
        key = row["id"]
        start,end = (key,float(row["origin"])),(key,float(row["epoch"]))
        if start not in changed and end not in changed:
            continue
        source = sat(final[start])
        target = sat(final[end])
        e1,r1,v1 = source.sgp4(jd,frac)
        e2,r2,v2 = target.sgp4(target.jdsatepoch,target.jdsatepochF)
        if e1 or e2:
            failures.append(dict(id=key,forecast=e1,reference=e2))
            continue
        raw.extend([(end[1],*r1,*v1,source.bstar),(end[1],*r2,*v2,target.bstar)])
        candidates.append(dict(id=key,cloud=row["cloud"],origin_conflict=start in changed,
                               label_conflict=end in changed,first_km=float(row["error_km"])))
    if candidates:
        x = transform(raw)[:,1:4]
        for row,diff in zip(candidates,np.linalg.norm(x[::2]-x[1::2],axis=1)/1000):
            row.update(last_km=float(diff),change_km=float(diff-row["first_km"]))
        save_csv(OUT/"duplicate-30d.csv",candidates)
    diffs = [abs(r["change_km"]) for r in candidates]
    report = dict(duplicates=counts,distinct_conflicted_epochs=len(changed),affected_tracks=len({k for k,t in changed}),
                  scored_original=len(rows),affected_scored=len(candidates),new_failures=failures,
                  median_abs_change_km=float(np.median(diffs)) if diffs else None,
                  max_abs_change_km=max(diffs,default=None))
    atomic(OUT/"duplicate-sensitivity.json",report)
    print(report)


if __name__=="__main__":
    main()

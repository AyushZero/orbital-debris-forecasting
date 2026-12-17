"""Evaluate unrefit SGP4 propagation on the preselected pilot label epochs."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from astropy.time import Time
from sgp4.api import SGP4_ERRORS, Satrec

from debris.prepare import CLEAN, RAW, DAY, atomic, transform, utc
from debris.run import HORIZONS, matches, prefix


def source_tle(key, epoch):
    year = datetime.fromtimestamp(epoch, timezone.utc).year
    with (RAW/f"gp-annual-{year}.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["NORAD_CAT_ID"]==key and abs(utc(row["EPOCH"])-epoch)<1e-6:
                return Satrec.twoline2rv(row["TLE_LINE1"],row["TLE_LINE2"])
    raise ValueError(f"No source element set at origin for {key}")


def main():
    p = Path("results/pilot/cosmos1408/seed0")
    cfg = json.loads((p/"fixed/manifest.json").read_text())
    rows = {}
    for key in cfg["test"]:
        track = np.load(CLEAN/f"{key}.npy")
        info = prefix(track)
        if info is None:
            rows[key] = {h:dict(status="short_prefix") for h in HORIZONS}
            continue
        i = info[0]
        labels = dict(matches(track,i))
        row = {h:dict(status="missing") for h in HORIZONS}
        rows[key] = row
        if not labels:
            continue
        sat = source_tle(key,track[i,0])
        for h,j in labels.items():
            epoch = track[j,0]
            time = Time(epoch,format="unix",scale="utc")
            code,r,v = sat.sgp4(time.jd1,time.jd2)
            if code:
                row[h] = dict(status=SGP4_ERRORS[code])
                continue
            y = transform([(epoch,*r,*v,sat.bstar)])[0]
            error = np.linalg.norm(y[1:4]-track[j,1:4])/1000
            row[h] = dict(status="ok",elapsed_days=(epoch-track[i,0])/DAY,error_km=error)
    summary = {}
    for h in HORIZONS:
        valid = [r[h]["error_km"] for r in rows.values() if r[h]["status"]=="ok"]
        summary[h] = dict(pairs=len(valid),median_km=float(np.median(valid)) if valid else None)
    atomic(p/"sgp4-comparator.json",dict(rows=rows,summary=summary))
    print(json.dumps(summary))


if __name__ == "__main__":
    main()

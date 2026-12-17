"""Score the last prefix TLE on the complete imported cohort, tracking all losses."""
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from astropy.time import Time
from sgp4.api import Satrec

from debris.prepare import CLEAN, RAW, DAY, DATES, atomic, transform, utc
from debris.run import prefix

OUT = Path("results/catalogue-reference")
# Added short-horizon diagnostics, original endpoints and tolerances unchanged.
TOLERANCE = {1: .25, 7: .5, 30: 1., 90: 1., 180: 1.}


def label(track, i, horizon):
    t = track[:,0]-track[i,0]
    j = int(np.argmin(abs(t-horizon*DAY)))
    if j <= i or abs(t[j]-horizon*DAY)>TOLERANCE[horizon]*DAY:
        return None
    return j


def collect():
    members = json.loads((CLEAN/"index.json").read_text())
    origins, rows, targets = {}, [], {}
    for key,cloud in members.items():
        track = np.load(CLEAN/f"{key}.npy")
        info = prefix(track)
        cutoff = min(utc(DATES[cloud])+426*DAY,utc("2023-01-01"))
        for horizon,tol in TOLERANCE.items():
            row = dict(id=key,cloud=cloud,horizon=horizon,status="short_prefix")
            rows.append(row)
            if info is None:
                continue
            i = info[0]
            origin = track[i,0]
            origins[key] = (origin,track[i,1:7].copy())
            row.update(origin=origin,window_cut=int(origin+(horizon+tol)*DAY>=cutoff))
            j = label(track,i,horizon)
            if j is None:
                row["status"] = "missing"
                continue
            row.update(status="pending",epoch=track[j,0],actual_days=(track[j,0]-origin)/DAY)
            targets[key,horizon] = track[j,1:7].copy()
    return origins,rows,targets


def sources(origins):
    selected = {}
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(newline="",encoding="utf-8-sig") as stream:
            for record in csv.DictReader(stream):
                key = record["NORAD_CAT_ID"]
                if key not in origins or key in selected:
                    continue
                if utc(record["EPOCH"]) != origins[key][0]:
                    continue
                sat = Satrec.twoline2rv(record["TLE_LINE1"],record["TLE_LINE2"])
                if sat.satnum != int(key):
                    raise ValueError(f"ID mismatch for {key}")
                selected[key] = sat
        print(path.name,len(selected),"origins recovered",flush=True)
    if selected.keys()!=origins.keys():
        raise ValueError(f"Missing {len(origins.keys()-selected.keys())} source TLEs")
    return selected


def error_metrics(predicted,observed):
    r,v = observed[:3],observed[3:]
    x = predicted[:3]
    radial = r/np.linalg.norm(r)
    normal = np.cross(r,v)
    normal /= np.linalg.norm(normal)
    along = np.cross(normal,radial)
    return dict(error_km=float(np.linalg.norm(x-r)/1000),
                phase_deg=float(np.degrees(np.arctan2(x@along,x@radial))),
                radius_delta_km=float((np.linalg.norm(x)-np.linalg.norm(r))/1000),
                cross_track_km=float((x-r)@normal/1000))


def stats(rows):
    valid = [row for row in rows if row["status"]=="ok"]
    counts = Counter(row["status"] for row in rows)
    result = dict(tracks=len(rows),eligible=len(rows)-counts["short_prefix"],scored=len(valid),
                  cut_windows=sum(row.get("window_cut",0) for row in rows),
                  missing=counts["missing"],short_prefix=counts["short_prefix"],
                  failures=sum(v for k,v in counts.items() if k.startswith("sgp4_")))
    if result["eligible"] != len(valid)+counts["missing"]+result["failures"]:
        raise ValueError("Incomplete outcome accounting")
    if valid:
        err = np.array([row["error_km"] for row in valid])
        result.update(mean_km=float(err.mean()),median_km=float(np.median(err)),
            p90_km=float(np.quantile(err,.9)),median_abs_phase_deg=float(np.median(
                [abs(row["phase_deg"]) for row in valid])),
            median_abs_radius_km=float(np.median([abs(row["radius_delta_km"]) for row in valid])))
        full = [row["error_km"] for row in valid if not row["window_cut"]]
        if full:
            result["complete_window_median_km"] = float(np.median(full))
    return result


def save_csv(path,rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    staged = path.with_suffix(".part")
    with staged.open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    staged.replace(path)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    origins,rows,targets = collect()
    save_csv(OUT/"eligibility.csv",rows)
    sats = sources(origins)
    # Verify that this baseline starts from the exact GP record retained by preprocessing.
    origin_states = []
    for key,sat in sats.items():
        status,r,v = sat.sgp4(sat.jdsatepoch,sat.jdsatepochF)
        if status:
            raise ValueError(f"Invalid origin for {key}")
        origin_states.append((origins[key][0],*r,*v,sat.bstar))
    delta = transform(origin_states)[:,1:7]-np.array([origins[k][1] for k in sats])
    check = dict(count=len(sats),max_position_m=float(np.linalg.norm(delta[:,:3],axis=1).max()),
                 max_velocity_m_s=float(np.linalg.norm(delta[:,3:],axis=1).max()))
    atomic(OUT/"origins.json",check)
    if check["max_position_m"]>.002 or check["max_velocity_m_s"]>5e-6:
        raise ValueError(check)
    for h in TOLERANCE:
        group = [r for r in rows if r["horizon"]==h]
        pending = [r for r in group if r["status"]=="pending"]
        times = Time([r["epoch"] for r in pending],format="unix",scale="utc")
        kept,raw = [],[]
        for row,jd,frac in zip(pending,times.jd1,times.jd2):
            sat = sats[row["id"]]
            status,r,v = sat.sgp4(jd,frac)
            if status:
                row["status"] = f"sgp4_{status}"
            else:
                kept.append(row)
                raw.append((row["epoch"],*r,*v,sat.bstar))
        if raw:
            for row,y in zip(kept,transform(raw)):
                row.update(error_metrics(y[1:7],targets[row["id"],h]))
                row["status"] = "ok"
        save_csv(OUT/f"events-{h}d.csv",group)
        print(h,stats(group),flush=True)
    table = [dict(cloud=c,horizon=h,**stats([r for r in rows if
             (c=="all" or r["cloud"]==c) and r["horizon"]==h]))
             for c in (*DATES,"all") for h in TOLERANCE]
    save_csv(OUT/"summary.csv",table)
    atomic(OUT/"complete.json",dict(origin_check=check,tolerance_days=TOLERANCE,rows=len(rows)))


if __name__=="__main__":
    main()

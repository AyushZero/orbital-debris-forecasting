"""Characterize when forecast labels are missing and how weather and altitude differ."""
from collections import Counter
import csv
from pathlib import Path
from datetime import datetime, timezone

import numpy as np

from debris.import_spacetrack import catalog
from debris.model import R
from debris.prepare import RAW, CLEAN, DAY, DATES, utc
from debris.report import read
from research.catalogue_reference import OUT, save_csv, TOLERANCE


def main():
    weather = {int(k):v for k,v in read(CLEAN/"weather.json").items()}
    members,_ = catalog(RAW/"space-track/satcat.csv")
    properties = {}
    rows = []
    for horizon in (30,90,180):
        with (OUT/f"events-{horizon}d.csv").open(newline="") as stream:
            for r in csv.DictReader(stream):
                if r["status"]=="short_prefix":
                    continue
                key = r["id"]
                origin = float(r["origin"])
                if key not in properties:
                    x = np.load(CLEAN/f"{key}.npy")
                    i = np.searchsorted(x[:,0],origin)
                    if x[i,0]!=origin:
                        raise ValueError(key)
                    day = int(origin//DAY)-1
                    flux, ap, *_ = weather[day]
                    properties[key] = dict(origin_altitude_km=float((np.linalg.norm(x[i,1:4])-R)/1000),
                        prior_ap=ap,prior_flux=flux,last_epoch=x[-1,0],
                        delay_days=(x[0,0]-utc(DATES[r["cloud"]]))/DAY)
                p = properties[key]
                target = origin+horizon*DAY
                lower = target-TOLERANCE[horizon]*DAY
                decay = members[key][1]
                status = r["status"]
                if status=="missing":
                    if int(r["window_cut"]):
                        status="window_clipped"
                    elif decay and utc(decay)+DAY<=lower:
                        status="recorded_decay_before_window"
                    elif p["last_epoch"]<lower:
                        status="observations_end_early"
                    else:
                        status="gap_around_target"
                elif status.startswith("sgp4_"):
                    status="propagation_failure"
                rows.append(dict(cloud=r["cloud"],horizon=horizon,status=status,**p))
    summaries = []
    for cloud in (*DATES,"all"):
        for h in (30,90,180):
            group = [r for r in rows if r["horizon"]==h and (cloud=="all" or r["cloud"]==cloud)]
            counts = Counter(r["status"] for r in group)
            record = dict(cloud=cloud,horizon=h,eligible=len(group),**counts)
            for name,subset in (("scored",[r for r in group if r["status"]=="ok"]),
                                ("unscored",[r for r in group if r["status"]!="ok"])):
                if subset:
                    for field in ("origin_altitude_km","prior_flux","prior_ap","delay_days"):
                        record[f"{name}_median_{field}"] = float(np.median([r[field] for r in subset]))
            summaries.append(record)
            if cloud=="all":
                print(h,counts)
    save_csv(OUT/"selection.csv",summaries)


if __name__=="__main__":
    main()

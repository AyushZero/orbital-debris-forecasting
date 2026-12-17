"""Orbit-averaged loss check with independent area/mass from 10.1029/2025AV002079, Table 1."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
from sgp4.api import Satrec
from research import h12
from research.energy_area import daily, PRIOR
from research.h16 import save_csv, digest, read, seal, log

OUT = Path("results/g-anchor-v1")
RATIOS = {"12388":.00531,"14483":.00537,"23278":.00531}


def main():
    OUT.mkdir(exist_ok=True)
    paths = [Path(__file__),Path("research/energy_area.py"),Path(h12.__file__),h12.CLEAN/"weather.json"]
    seal(OUT/"protocol.json",{p.as_posix():digest(p) for p in paths})
    save_csv(OUT/"members.csv",[dict(id=k,group="anchor",decay="",area_mass=v) for k,v in RATIOS.items()])
    with patch.object(h12,"OUT",OUT):
        h12.extract(2025)
        tracks = h12.tracks(2025)
    weather = {int(k):v for k,v in read(h12.CLEAN/"weather.json").items()}
    rows = []
    for key,area in RATIOS.items():
        for interval in range(12):
            start = h12.utc(2025)+interval*30*h12.DAY
            sats = {t:Satrec.twoline2rv(*pair[:2]) for t,pair in tracks[key].items()
                    if start<=t<start+30*h12.DAY}
            row = dict(id=key,interval=interval,n=len(sats),status="sparse")
            if len(sats)>=10 and max(sats)-min(sats)>=25*h12.DAY:
                fit = daily(sats,weather)
                row["status"] = fit["estimate"]
                if fit["estimate"]=="ok":
                    expected = fit["prior_loss_m"]*area/PRIOR
                    row.update(expected_m=expected,observed_m=fit["observed_loss_m"],
                               ratio=fit["observed_loss_m"]/expected)
            rows.append(row)
    save_csv(OUT/"intervals.csv",rows)
    test = []
    for i in range(12):
        available = {r["id"]:r for r in rows if r["interval"]==i and r["status"]=="ok"}
        if len(available)!=3:
            continue
        factor = np.mean([available[k]["ratio"] for k in ("12388","14483")])
        target = available["23278"]
        obs, pred = target["observed_m"],target["expected_m"]
        test.append(dict(interval=i,factor=factor,observed_m=obs,expected_m=pred,
                         original_abs_m=abs(obs-pred),adjusted_abs_m=abs(obs-factor*pred)))
    if not test:
        raise ValueError("No simultaneous calibration intervals")
    save_csv(OUT/"heldout.csv",test)
    outcome = {k:float(np.median([r[k] for r in test])) for k in ("factor","original_abs_m","adjusted_abs_m")}
    seal(OUT/"complete.json",dict(n=len(test),**outcome,inputs=digest(OUT/"protocol.json"),
                                  table=digest(OUT/"heldout.csv")))
    log(f"E06 sphere check complete. {len(test)} windows, medians {outcome}.")


if __name__=="__main__":
    main()

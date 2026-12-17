"""Audit the temporal split, replay raw forecasts, and tabulate H12."""
from collections import Counter
from math import dist
import numpy as np
from sgp4.api import Satrec
from research.h12 import OUT, YEARS, DAY, DAYS, load, read, seal, digest, tracks, save_csv
from research.calendar_recalibrate import calibration
from research.confirm_eval import col, measure


def replay(year, rows, elements):
    sats = {}
    maximum = 0.
    for r in rows:
        pair = []
        for field in ("origin","epoch"):
            t = float(r[field])
            key = r["id"],t
            if key not in sats:
                sats[key] = Satrec.twoline2rv(*elements[r["id"]][t][:2])
            pair.append(sats[key])
        origin, target = pair
        a, p, _ = origin.sgp4(target.jdsatepoch,target.jdsatepochF)
        b, q, _ = target.sgp4(target.jdsatepoch,target.jdsatepochF)
        assert not a and not b and 29*DAY<=float(r["epoch"])-float(r["origin"])<=31*DAY
        maximum = max(maximum,abs(dist(p,q)-float(r["sgp4"])))
    assert maximum<1e-7
    return dict(year=year,pairs=len(rows),max_error_difference_km=maximum)


def main():
    groups = read(OUT/"selected.json")["groups"]
    data = {}
    checks = []
    coverage = []
    for year in YEARS:
        folder = OUT/str(year)
        all_good = []
        for g in groups:
            path = folder/f"{g}.csv"
            receipt = read(folder/f"{g}-scores.json")
            assert digest(path)==receipt["table"]
            rows = load(path)
            good = data[year,g] = [r for r in rows if r["status"]=="ok"]
            assert len(good)==receipt["matched"]==len({(r["id"],r["day"]) for r in good})
            all_good.extend(good)
            for day in DAYS:
                c = Counter(r["status"] for r in rows if int(r["day"])==day)
                coverage.append(dict(year=year,group=g,day=day,**{k:c[k] for k in
                    ("absent","stale","short","missing","invalid","ok")}))
        checks.append(replay(year,all_good,tracks(year)))
    summary = []
    details = []
    for g in groups:
        past, test = data[2024,g],data[2025,g]
        params = read(OUT/"2024"/f"{g}-calibration.json")
        assert params["source"]==digest(OUT/"2024"/f"{g}.csv")
        actual = calibration(past,min(col(test,"origin")))
        assert actual["gap_days"]>=params["gap_days"]>=5
        assert actual["constant"]==params["constant"] and actual["factor"]==params["factor"]
        known = {r["id"] for r in past}
        y = col(test,"sgp4")
        frozen = col(test,"sgp4_frozen")
        estimates = dict(frozen=frozen,adjusted=frozen*params["factor"],
                         local_constant=np.full(len(y),params["constant"]),
                         global_constant=col(test,"global_constant"),
                         history=col(test,"history_radius"),bstar=col(test,"bstar_radius"))
        masks = dict(all=np.ones(len(y),bool),
                     repeated=np.array([r["id"] in known for r in test]))
        masks["absent_prior"] = ~masks["repeated"]
        masks["ecc_above_cal"] = col(test,"ecc")>.04302
        masks["ecc_in_cal_range"] = ~masks["ecc_above_cal"]
        masks["perigee_below_450"] = col(test,"perigee")<450
        masks["perigee_at_least_450"] = ~masks["perigee_below_450"]
        windows = {day:col(test,"day")==day for day in DAYS}
        for method,x in estimates.items():
            window_rows = [dict(group=g,method=method,day=d,**measure(y[i],x[i]))
                           for d,i in windows.items() if i.any()]
            details.extend(window_rows)
            for tag,i in masks.items():
                result = measure(y[i],x[i]) if i.any() else dict(n=0,coverage="",median_km="",loss="")
                summary.append(dict(group=g,method=method,scope=tag,
                    ids=len({r["id"] for r,keep in zip(test,i) if keep}),
                    raw_p90=np.quantile(y[i],.9) if i.any() else "",
                    min_window_coverage=min(r["coverage"] for r in window_rows) if tag=="all" else "",
                    **result))
    tables = dict(summary=summary,windows=details,coverage=coverage,replay=checks)
    for name,rows in tables.items():
        save_csv(OUT/(name+".csv"),rows)
    seal(OUT/"complete.json",{k:digest(OUT/(k+".csv")) for k in tables})


if __name__=="__main__":
    main()


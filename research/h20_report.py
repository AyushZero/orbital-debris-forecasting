"""Reproduce H18 predictions and evaluate the frozen H19 floor on fresh launches."""
from pathlib import Path
from unittest.mock import patch
from collections import Counter
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h12, h16_model, h18
from research.h19_guard import guarded
from research.h20 import ROOT, SCHEDULES, read, load, save_csv, seal, digest, verify, log
from research.h18 import metrics, col, replay


def verify_freeze():
    verify(ROOT/"protocol.json")
    verify(ROOT/"freeze.json")


def freeze():
    verify(ROOT/"protocol.json")
    verify(h18.ROOT/"protocol.json")
    verify(h18.ROOT/"complete.json")
    groups = read(ROOT/"selected.json")["groups"]
    assert groups
    files = [Path(__file__),ROOT/"selected.json",ROOT/"inventory.csv",ROOT/"members.csv",
             h18.FIXED,h18.ROOT/"training.json",h12.CLEAN/"weather.json",ROOT/"protocol.json"]
    held = {r["id"] for r in load(ROOT/"members.csv")}
    for path,expected in read(h18.ROOT/"training.json")["sources"].items():
        assert digest(Path(path))==expected
        assert held.isdisjoint(r["id"].zfill(5) for r in load(Path(path)))
        files.append(Path(path))
    for group in groups:
        files.extend(ROOT/"2024"/(group+suffix) for suffix in (".csv","-scores.json","-calibration.json"))
    seal(ROOT/"freeze.json",{p.as_posix():digest(p) for p in files})
    log("H20d Verified disjoint training IDs and sealed 2024 calibration. Next python -m research.h20 2025.")


def variants(blend,fixed,solar):
    floor = guarded(blend,fixed)["floor"]
    return dict(fixed=fixed,blend=blend,floor=floor,floor95=np.maximum(blend,.95*fixed),
                solar=blend*solar,protected=floor*solar)


def summarize(rows):
    keys = ("loss","coverage","gap","minimum","minimum10","median_km","mean_excess")
    return dict(**{k:np.mean([r[k] for r in rows]) for k in keys},
                worst=min(r["minimum"] for r in rows),low=sum(r["low"] for r in rows),
                windows=sum(r["windows"] for r in rows))


def schedule(start,dates,groups,observations,weather):
    table = load(ROOT/str(start)/"predictions.csv")
    stats, windows, predictions, omissions = [], [], [], []
    solar = {d:h16_model.factors(d,[],weather) for d in dates}
    for group in groups:
        rows = [r for r in table if r["group"]==group]
        test = [r for r in observations[group] if int(r["day"]) in dates]
        assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in test]
        y = col(rows,"error")
        np.testing.assert_allclose(y,col(test,"sgp4"))
        days = col(rows,"day")
        for r in test:
            assert (solar[int(r["day"])]["last_weather_day"]+1)*86400<=float(r["origin"])
        methods = variants(col(rows,"blend"),col(rows,"fixed"),np.array([solar[d]["solar"] for d in days]))
        for i,r in enumerate(rows):
            predictions.append(dict(start=start,group=group,id=r["id"],day=r["day"],error=y[i],
                                    **{k:x[i] for k,x in methods.items()}))
        for name,x in methods.items():
            assert np.isfinite(x).all() and (x>0).all()
            per_day = []
            for d in np.unique(days):
                mask = days==d
                per_day.append(dict(start=start,group=group,method=name,day=int(d),
                                    solar_factor=solar[d]["solar"],**metrics(y[mask],x[mask])))
            windows.extend(per_day)
            for i,d in enumerate([None,*dates]):
                subset = [r for r in per_day if r["day"]!=d]
                keep = np.ones(len(y),dtype=bool) if d is None else days!=d
                scores = metrics(y[keep],x[keep])
                ample = [r["coverage"] for r in subset if r["n"]>=10]
                row = dict(start=start,group=group,method=name,**scores,gap=abs(scores["coverage"]-.9),
                           minimum=min(r["coverage"] for r in subset),minimum10=min(ample) if ample else np.nan,
                           windows=len(subset),low=sum(r["coverage"]<.8 for r in subset))
                if i==0:
                    stats.append(row)
                else:
                    omissions.append(dict(position=i,**row))
    save_csv(ROOT/f"predictions-{start}.csv",predictions)
    return stats,windows,omissions


def report():
    verify_freeze()
    groups = read(ROOT/"selected.json")["groups"]
    inventory = load(ROOT/"inventory.csv")
    strict = [g for g in groups if all(int(r["ids"])>=30 for r in inventory if r["group"]==g)]
    checks, counts = [], []
    with patch.object(h12,"OUT",ROOT), patch.object(h16_model,"ROOT",ROOT):
        for year in (2024,2025):
            folder = ROOT/str(year)
            verify(folder/"forecast-inputs.json")
            obs = {g:h16_model.observations(g,year) for g in groups}
            for g in groups:
                statuses = Counter(r["status"] for r in load(folder/(g+".csv")))
                counts.append(dict(year=year,group=g,ids=len({r["id"] for r in obs[g]}),
                                   **{s:statuses[s] for s in ("ok","absent","stale","short","missing","invalid")}))
            checks.append(replay(year,[r for batch in obs.values() for r in batch],h12.tracks(year)))
            log(f"H20f Replayed {checks[-1]['pairs']} discrepancies for {year}.")
    save_csv(ROOT/"replay.csv",checks)
    save_csv(ROOT/"availability.csv",counts)
    weather = read(h12.CLEAN/"weather.json")
    model,latest = h18.train()
    summary,windows,omissions = [],[],[]
    with patch.object(h18,"ROOT",ROOT),patch.object(h18,"OLD",ROOT),patch.object(h16_model,"ROOT",ROOT):
        for start,dates in SCHEDULES.items():
            h18.evaluate(start,dates,ROOT,model,latest,read(h18.FIXED)["constant"])
            stats,per_day,omit = schedule(start,dates,groups,obs,weather)
            summary.extend(stats)
            windows.extend(per_day)
            omissions.extend(omit)
            log(f"H20g Schedule {start} complete with {len(per_day)} method-window rows.")
    macro,sensitivity = [],[]
    for name in sorted({r["method"] for r in summary}):
        rows = [r for r in summary if r["method"]==name]
        scopes = {"all":rows,"strict":[r for r in rows if r["group"] in strict]}
        for start in SCHEDULES:
            scopes[str(start)] = [r for r in rows if r["start"]==start]
        for scope,selected in scopes.items():
            if selected:
                macro.append(dict(scope=scope,method=name,groups=len({r["group"] for r in selected}),
                                  **summarize(selected)))
        for group in groups:
            subset = [r for r in rows if r["group"]!=group]
            if subset:
                sensitivity.append(dict(omit=group,method=name,**summarize(subset)))
        for i in range(1,9):
            subset = [r for r in omissions if r["position"]==i and r["method"]==name]
            sensitivity.append(dict(omit=f"position-{i}",method=name,**summarize(subset)))
    for name,rows in (("macro",macro),("windows",windows),("summary",summary),("sensitivity",sensitivity)):
        save_csv(ROOT/(name+".csv"),rows)
    files = [ROOT/"freeze.json",*ROOT.glob("*.csv"),*[ROOT/str(s)/"complete.json" for s in SCHEDULES]]
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in files})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        {"freeze":freeze,"report":report}[sys.argv[1]]()

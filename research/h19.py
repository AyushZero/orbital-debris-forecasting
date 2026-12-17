"""Chronological coverage calibration with an explicit outcome embargo."""
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch
import math
import numpy as np
from threadpoolctl import threadpool_limits
from research import h17, h18, h16_model
from research.h18 import OLD, FIXED, load, read, seal, digest, verify, save_csv, log, metrics, replay, h12
from research.rolling_eval import threshold

ROOT = Path("results/h19-v1")
SCHEDULES = {start:list(range(start,start+320,40)) for start in (30,40)}
REFERENCE = (50,25,35,45)


def calibration(history, cutoff):
    matured = [window for window in history if window[0] <= cutoff-5*86400][-2:]
    groups = {}
    for _, rows in matured:
        for row in rows:
            groups.setdefault(row["group"],[]).append(row)
    ratios, fallback = {}, {}
    for group, rows in groups.items():
        if len(rows)<10:
            continue
        y, blend, fixed = (np.array([float(row[k]) for row in rows]) for k in ("error","blend","fixed"))
        ratios[group] = threshold(y/blend)
        coverage = np.mean(y<=blend)
        fallback[group] = bool(coverage<.85 and np.mean(y<=fixed)>coverage)
    if len(ratios)<3:
        return {}, {}, 0, ""
    pooled = float(np.median(list(ratios.values())))
    factors = {k:float(np.clip((v*pooled)**.25,.9,1.15)) for k,v in ratios.items()}
    factors["default"] = float(np.clip(math.sqrt(pooled),.9,1.15))
    return factors, fallback, len(ratios), max(window[0] for window in matured)


def adjust(rows):
    history, ledger, output = [], [], []
    days = sorted({int(r["day"]) for r in rows})
    for day in days:
        current = [r for r in rows if int(r["day"])==day]
        cutoff = min(float(r["origin"]) for r in current)
        factors,fallback,groups,last = calibration(history,cutoff)
        for group in sorted({r["group"] for r in current}):
            factor = factors.get(group,factors.get("default",1.))
            used = fallback.get(group,False)
            ledger.append(dict(day=day,group=group,cutoff=cutoff,last_epoch=last,
                               groups=groups,factor=factor,fallback=int(used)))
            for row in current:
                if row["group"]!=group:
                    continue
                blend,fixed = float(row["blend"]), float(row["fixed"])
                route = .5*(blend+fixed) if used else blend
                output.append(dict(**row,signed=blend*factor,fallback=route,combined=route*factor))
        history.append((max(float(r["epoch"]) for r in current),current))
    return output, ledger


def score_schedules(model,latest,constant):
    dates = sorted(day for days in SCHEDULES.values() for day in days)
    for rel in ["members.csv","selected.json","inventory.csv","2025/extract.json"]+[
            f"2024/{g}-calibration.json" for g in read(OLD/"selected.json")["groups"]]:
        path = ROOT/rel
        path.parent.mkdir(exist_ok=True,parents=True)
        if not path.exists():
            copyfile(OLD/rel,path)
        assert digest(path)==digest(OLD/rel)
    with patch.object(h17,"ROOT",ROOT),patch.object(h17,"DAYS",dates):
        h17.score()
    with patch.object(h16_model,"ROOT",ROOT),patch.object(h12,"OUT",OLD):
        rows = [r for g in read(OLD/"selected.json")["groups"] for r in h16_model.observations(g,2025)]
        save_csv(ROOT/"replay.csv",[replay(2025,rows,h12.tracks(2025))])
    for start,days in SCHEDULES.items():
        with patch.object(h18,"ROOT",ROOT):
            h18.evaluate(start,days,ROOT,model,latest,constant)


def process(start):
    folder = ROOT/str(start)
    extra = start in SCHEDULES
    source = folder if extra else h18.ROOT/str(start)
    verify(source/"complete.json")
    sample = load(source/"predictions.csv")
    origin_source = ROOT if extra else (h18.ROOT if start==50 else h17.ROOT)
    origins = {}
    with patch.object(h16_model,"ROOT",origin_source):
        for group in read(OLD/"selected.json")["groups"]:
            for r in h16_model.observations(group,2025):
                origins[group,r["id"],r["day"]] = (r["origin"],r["epoch"],r["sgp4"])
    for row in sample:
        origin,epoch,error = origins[row["group"],row["id"],row["day"]]
        assert float(error)==float(row["error"])
        row.update(origin=origin,epoch=epoch)
    tuned,ledger = adjust(sample)
    folder.mkdir(exist_ok=True)
    windows, summary, omissions = [], [], []
    for group in sorted({r["group"] for r in tuned}):
        batch = [r for r in tuned if r["group"]==group]
        y = np.array([float(r["error"]) for r in batch])
        days = np.array([int(r["day"]) for r in batch])
        grid = sorted({int(r["day"]) for r in tuned})
        for name in ("fixed","blend","signed","fallback","combined"):
            x = np.array([float(r[name]) for r in batch])
            by_day = []
            for d in np.unique(days):
                mask = days==d
                by_day.append(dict(start=start,group=group,method=name,day=int(d),**metrics(y[mask],x[mask])))
            windows.extend(by_day)
            stats = metrics(y,x)
            summary.append(dict(start=start,group=group,method=name,**stats,gap=abs(stats["coverage"]-.9),
                                minimum=min(r["coverage"] for r in by_day),
                                low=sum(r["coverage"]<.8 for r in by_day),windows=len(by_day)))
            for i,d in enumerate(grid):
                mask = days!=d
                omit = metrics(y[mask],x[mask])
                omissions.append(dict(start=start,position=i+1,group=group,method=name,
                                      loss=omit["loss"],gap=abs(omit["coverage"]-.9)))
    for name,data in (("calibrated",tuned),("ledger",ledger),("calibration-summary",summary),
                      ("calibration-windows",windows),("omit",omissions)):
        save_csv(folder/(name+".csv"),data)
    log(f"H19 schedule {start} calibration saved ({len(tuned)} matched rows).")
    return summary,omissions


def main():
    ROOT.mkdir(exist_ok=True)
    paths=[Path(__file__),Path("H19_PROTOCOL.md"),Path(h18.__file__),h18.ROOT/"complete.json",FIXED,
           h17.ROOT/"complete.json",OLD/"protocol.json"]
    verify(h18.ROOT/"protocol.json")
    verify(h18.ROOT/"complete.json")
    verify(h17.ROOT/"complete.json")
    verify(OLD/"protocol.json")
    h16_model.verify_freeze()
    seal(ROOT/"protocol.json",{p.as_posix():digest(p) for p in paths})
    model,latest = h18.train()
    score_schedules(model,latest,read(FIXED)["constant"])
    scores, omit = [], []
    for start in (*SCHEDULES,*REFERENCE):
        summary,omissions = process(start)
        scores.extend(summary)
        omit.extend(omissions)
    macro, sensitivity = [], []
    keys = ("loss","coverage","gap","minimum","median_km","mean_excess")
    for scope,starts in (("new",SCHEDULES),("reference",REFERENCE),*[(str(s),[s]) for s in (*SCHEDULES,*REFERENCE)]):
        for method in ("fixed","blend","signed","fallback","combined"):
            selection = [r for r in scores if r["start"] in starts and r["method"]==method]
            macro.append(dict(scope=scope,method=method,**{k:np.mean([r[k] for r in selection]) for k in keys},
                              low=sum(r["low"] for r in selection),windows=sum(r["windows"] for r in selection)))
            if scope=="new":
                for i in range(1,9):
                    matched = [r for r in omit if r["start"] in starts and r["method"]==method and r["position"]==i]
                    sensitivity.append(dict(position=i,method=method,
                                       **{k:np.mean([r[k] for r in matched]) for k in ("loss","gap")}))
    save_csv(ROOT/"macro.csv",macro)
    save_csv(ROOT/"sensitivity.csv",sensitivity)
    paths = [ROOT/"macro.csv",ROOT/"replay.csv",ROOT/"sensitivity.csv",ROOT/"protocol.json",
             *[p for s in (*SCHEDULES,*REFERENCE) for p in (ROOT/str(s)).glob("*.csv")]]
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in paths})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main()

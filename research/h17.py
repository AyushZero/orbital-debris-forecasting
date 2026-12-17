"""Checkpoint H17 development using verified H16 elements and calibration."""
from pathlib import Path
from shutil import copyfile
import sys
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

from research import h12, h16, h16_model, calendar_data
from research.h16 import read, digest, seal, verify, load, save_csv, log
from research.h12_report import replay
from research.rolling_eval import col
from research.h16_report import metrics, window_stats

ROOT = Path("results/h17-dev-v1")
OLD = h16.ROOT
SCHEDULES = {start: list(range(start,start+320,40)) for start in (25,35,45)}
DAYS = sorted(day for dates in SCHEDULES.values() for day in dates)


def peak_factor(weather, cutoff):
    previous = np.array([weather[str(i)][0] for i in range(cutoff-31,cutoff-3)])
    if not np.all(np.isfinite(previous) & (previous > 0)):
        raise ValueError("Missing or invalid historical flux")
    peak = np.convolve(previous[:-7], np.ones(5)/5, mode="valid").max()
    ratio = peak / previous[-7:].mean()
    return ratio, float(np.clip(ratio/1.35,1,1.5))


def freeze():
    ROOT.mkdir(exist_ok=True)
    verify(OLD/"protocol.json")
    verify(OLD/"2025"/"forecast-inputs.json")
    manifest = h16_model.verify_freeze()
    paths = [Path(__file__),Path("H17_PROTOCOL.md"),Path("research/h16_report.py"),
             OLD/"freeze.json",OLD/"adjustments.csv",OLD/"2025"/"forecast-inputs.json",
             h12.CLEAN/"weather.json"]
    assert digest(OLD/"adjustments.csv") == read(OLD/"complete.json")["tables"]["adjustments.csv"]
    for relative in ["members.csv","selected.json","inventory.csv","2025/extract.json"] + [
            f"2024/{g}-calibration.json" for g in manifest["anchors"]]:
        src, dst = OLD/relative, ROOT/relative
        dst.parent.mkdir(exist_ok=True,parents=True)
        if not dst.exists() or digest(dst)!=digest(src):
            copyfile(src,dst)
        paths.extend([src,dst])
    seal(ROOT/"protocol.json",{p.as_posix():digest(p) for p in paths})
    log("H17d Model and schedules sealed. Next python -m research.h17 score.")


def score():
    verify(ROOT/"protocol.json")
    with patch.object(h12,"OUT",OLD):
        records = h12.tracks(2025)
    with patch.object(h12,"OUT",ROOT), patch.object(h12,"DAYS",DAYS), patch.object(
            calendar_data,"DAYS",DAYS), patch.object(h12,"tracks",return_value=records), patch.object(
            h12,"log",lambda message:log(message.replace("H12","H17e"))):
        timing = h12.timing(2025,load(ROOT/"members.csv"),records)
        save_csv(ROOT/"2025"/"timing.csv",timing)
        h12.forecast(2025)


def evaluate(start, dates, batches, manifest, weather, constant):
    folder = ROOT / str(start)
    folder.mkdir(exist_ok=True)
    if (folder/"complete.json").exists():
        verify(folder/"complete.json")
        return
    selected = {(year,g): rows if year==2024 else [r for r in rows if int(r["day"]) in dates]
                for (year,g),rows in batches.items()}
    with patch.object(h16_model,"DATES",{2025:dates}):
        outputs, ledger = h16_model.predictions(selected,manifest)
    factors = {}
    for entry in ledger:
        cutoff = int(h12.utc(2025)/86400)+entry["day"]
        ratio, factor = peak_factor(weather,cutoff)
        entry.update(peak_ratio=ratio,peak_factor=factor,constant=constant)
        factors[entry["day"]] = factor
    save_csv(folder/"adjustments.csv",ledger)
    detail, summary, windows = [], [], []
    for g, methods in outputs.items():
        rows = selected[2025,g]
        days = col(rows,"day")
        y = col(rows,"sgp4")
        scale = np.array([factors[d] for d in days])
        methods.update(peak=methods["joint"]*scale,peak_solar=methods["solar"]*scale,
                       constant=methods["feedback"]*constant)
        detail.extend(dict(launch=g,id=r["id"],day=r["day"],epoch=r["epoch"],error=y[i],
                           **{k:x[i] for k,x in methods.items()}) for i,r in enumerate(rows))
        for method,x in methods.items():
            assert np.isfinite(x).all() and np.all(x>0)
            by_day = []
            for day in dates:
                mask = days==day
                if mask.any():
                    by_day.append(dict(start=start,group=g,method=method,day=day,**metrics(y[mask],x[mask])))
            windows.extend(by_day)
            for scope,keep in (("all",days>0),("outside",abs(days-260)>20)):
                stats = metrics(y[keep],x[keep])
                included = [r for r in by_day if scope=="all" or abs(r["day"]-260)>20]
                summary.append(dict(start=start,group=g,method=method,scope=scope,**stats,
                                    gap=abs(stats["coverage"]-.9),**window_stats(included)))
    for name,data in (("predictions",detail),("summary",summary),("windows",windows)):
        save_csv(folder/(name+".csv"),data)
    seal(folder/"complete.json",{p.as_posix():digest(p) for p in folder.glob("*.csv")})
    log(f"H17f Schedule {start} complete with {len(detail)} matched outcomes.")


def report():
    verify(ROOT/"protocol.json")
    verify(ROOT/"2025"/"forecast-inputs.json")
    manifest = h16_model.verify_freeze()
    weather = read(h12.CLEAN/"weather.json")
    constant = float(np.exp(np.log(col(load(OLD/"adjustments.csv"),"joint")).mean()))
    batches, availability = {}, []
    for g in manifest["anchors"]:
        batches[2024,g] = h16_model.observations(g,2024)
        with patch.object(h16_model,"ROOT",ROOT):
            batches[2025,g] = h16_model.observations(g,2025)
        rows = load(ROOT/"2025"/(g+".csv"))
        for day in DAYS:
            statuses = [r["status"] for r in rows if int(r["day"])==day]
            availability.append(dict(group=g,day=day,**{s:statuses.count(s) for s in
                ("absent","stale","short","missing","invalid","ok")}))
    save_csv(ROOT/"availability.csv",availability)
    with patch.object(h12,"OUT",OLD):
        rows = [r for g in manifest["anchors"] for r in batches[2025,g]]
        save_csv(ROOT/"replay.csv",[replay(2025,rows,h12.tracks(2025))])
    for start,dates in SCHEDULES.items():
        evaluate(start,dates,batches,manifest,weather,constant)
    summary = [r for start in SCHEDULES for r in load(ROOT/str(start)/"summary.csv")]
    macro = []
    for start in ["all",*map(str,SCHEDULES)]:
        for scope in ("all","outside"):
            for method in sorted({r["method"] for r in summary}):
                subset = [r for r in summary if r["scope"]==scope and r["method"]==method
                          and (start=="all" or start==r["start"])]
                keys = ("coverage","gap","loss","median_km","minimum","below80","mean_excess")
                assert len(subset)==len(manifest["anchors"])*(3 if start=="all" else 1)
                macro.append(dict(start=start,scope=scope,method=method,
                                  **{k:float(col(subset,k).mean()) for k in keys}))
    save_csv(ROOT/"macro.csv",macro)
    paths = [ROOT/str(s)/"complete.json" for s in SCHEDULES] + list(ROOT.glob("*.csv"))
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in paths})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        {"freeze":freeze,"score":score,"report":report}[sys.argv[1]]()

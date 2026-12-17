"""Rehearse and freeze supplemental solar adjustments for the later-year run."""
from pathlib import Path
import sys
import numpy as np
from research import h17, h19_transfer
from research.h20_stress import extensions
from research.h20_report import ROOT, read, load, seal, digest, verify, save_csv, metrics, col, h12, h16_model

DEST = ROOT/"transfer"


def radii(rows, year, weather):
    days = col(rows,"day").astype(int)
    start = int(h12.utc(year)/86400)
    values = {}
    for day in np.unique(days):
        boundary = start+int(day)
        solar = h16_model.factors(boundary-int(h12.utc(2025)/86400),[],weather)["solar"]
        _,peak = h17.peak_factor(weather,boundary)
        values[day] = solar,peak
    solar,peak = np.array([values[d] for d in days]).T
    return extensions(col(rows,"blend"),col(rows,"fixed"),solar,peak)


def main(action):
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"complete.json")
    weather = read(h12.CLEAN/"weather.json")
    source = h19_transfer.DEST
    if action=="rehearse":
        for start in (20,40):
            rows = load(ROOT/f"predictions-{start}.csv")
            expected = load(ROOT/"exploratory"/f"H20-{start}.csv")
            for table in (rows,expected):
                table.sort(key=lambda r:(r["group"],r["id"],int(r["day"])))
            assert [(r["group"],r["id"],r["day"]) for r in rows]==[
                (r["group"],r["id"],r["day"]) for r in expected]
            for method,x in radii(rows,2025,weather).items():
                np.testing.assert_allclose(x,col(expected,method),rtol=1e-13)
        paths = [Path(__file__),ROOT/"complete.json",ROOT/"exploratory"/"complete.json",
                 h12.CLEAN/"weather.json",source/"inputs.json",Path(h17.__file__),
                 Path(h16_model.__file__),Path("research/h20_report.py"),Path("research/h20_stress.py")]
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        print("Reproduced 3,019 historical comparisons for all six variants.")
        return
    verify(DEST/"inputs.json")
    verify(source/"complete.json")
    groups = [r["group"] for r in load(source/"summary.csv") if r["method"]=="floor"]
    summary,windows = [],[]
    for group in groups:
        rows = load(source/f"{group}.csv")
        methods = radii(rows,2026,weather)
        np.testing.assert_allclose(methods["floor"],col(rows,"floor"))
        days,y = col(rows,"day"),col(rows,"error")
        save_csv(DEST/f"{group}.csv",[dict(id=r["id"],day=r["day"],error=y[i],
                 **{k:x[i] for k,x in methods.items()}) for i,r in enumerate(rows)])
        for method,x in methods.items():
            local = []
            for day in np.unique(days):
                mask = days==day
                local.append(dict(group=group,day=int(day),method=method,**metrics(y[mask],x[mask])))
            windows.extend(local)
            stats = metrics(y,x)
            summary.append(dict(group=group,method=method,**stats,gap=abs(stats["coverage"]-.9),
                                minimum=min(r["coverage"] for r in local),windows=len(local),
                                low=sum(r["coverage"]<.8 for r in local)))
    macro = []
    for method in methods:
        subset = [r for r in summary if r["method"]==method]
        keys = ("loss","coverage","gap","minimum","median_km","mean_excess")
        macro.append(dict(method=method,**{k:np.mean([r[k] for r in subset]) for k in keys},
                          low=sum(r["low"] for r in subset),windows=sum(r["windows"] for r in subset)))
    for name,table in (("summary",summary),("windows",windows),("macro",macro)):
        save_csv(DEST/(name+".csv"),table)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in
         [DEST/"inputs.json",source/"complete.json",*DEST.glob("*.csv")]})


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Use rehearse or run with assertions enabled")
    main(sys.argv[1])

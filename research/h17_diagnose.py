"""Retrospective H16 diagnostics. Future weather is used only in this module."""
from pathlib import Path
import numpy as np
from research.h16 import ROOT as OLD, read, load, digest, save_csv, seal
from research.h12 import CLEAN, utc

ROOT = Path("results/h17-dev-v1")
AFFECTED = tuple(g for g in read(OLD/"selected.json")["groups"] if g != "sl14_91")


def summarize(rows):
    return dict(n=len(rows), **{key: float(np.median([r[key] for r in rows]))
                for key in ("age", "nobs", "ratio", "radius", "error", "relative_b", "along")},
                coverage=np.mean([r["ratio"] <= 1 for r in rows]),
                positive_along=np.mean([r["along"] > 0 for r in rows]))


def main():
    ROOT.mkdir(exist_ok=True)
    weather = read(CLEAN / "weather.json")
    data = {}
    sources = [Path(__file__), CLEAN / "weather.json"]
    for group in read(OLD / "selected.json")["groups"]:
        path = OLD / "2025" / (group + ".csv")
        pred = OLD / (group + "-predictions.csv")
        sources.extend([path, pred])
        assert digest(path) == read(path.with_name(group + "-scores.json"))["table"]
        assert digest(pred) == read(OLD / "complete.json")["tables"][pred.name]
        table = {(p["id"],p["day"]):p for p in load(pred)}
        for row in load(path):
            if row["status"] != "ok":
                continue
            p = table[row["id"],row["day"]]
            radius = float(p["joint"])
            error = float(row["sgp4"])
            pos = np.array([float(row["base_"+k]) for k in "xyz"])
            vel = np.array([float(row["base_"+k]) for k in "uvw"])
            delta = np.array([float(row["truth_"+k]) for k in "xyz"]) - pos
            tangential = vel - pos * np.dot(pos, vel) / np.dot(pos, pos)
            along = np.dot(delta, tangential) / np.linalg.norm(tangential)
            data[group, row["id"], int(row["day"])] = dict(
                ratio=error/radius, radius=radius, error=error, age=float(row["age"]),
                nobs=float(row["nobs"]), along=along,
                relative_b=abs(float(row["bstar"])) / (abs(float(row["median_b"])) + 1e-7))
    summary, matched = [], []
    for day in range(20,301,40):
        date = int(utc(2025)/86400) + day
        # Days -10 through -4 precede the earliest possible origin.
        before = np.array([weather[str(i)][:2] for i in range(date-10,date-3)])
        after = np.array([weather[str(i)][:2] for i in range(date,date+27)])
        for scope in ("affected","other"):
            rows = [r for (g,k,d),r in data.items() if d == day and (g in AFFECTED)==(scope=="affected")]
            summary.append(dict(day=day,scope=scope,**summarize(rows),
                                prior_flux=before[:,0].mean(),prior_ap=before[:,1].mean(),
                                later_flux=after[:,0].mean(),later_ap=after[:,1].mean()))
    for group in AFFECTED:
        ids = [k for g,k,d in data if g==group and d==260 and
               all((g,k,t) in data for t in (220,300))]
        for day in (220,260,300):
            matched.append(dict(group=group,day=day,**summarize([data[group,k,day] for k in ids])))
    daily = []
    for d in range(225,292):
        date = int(utc(2025)/86400)+d
        f, ap = weather[str(date)][:2]
        daily.append(dict(day=d,flux=f,ap=ap))
    save_csv(ROOT/"weather.csv",daily)
    save_csv(ROOT/"diagnosis.csv",summary)
    save_csv(ROOT/"paired.csv",matched)
    seal(ROOT/"diagnosis.json",{p.as_posix():digest(p) for p in sources})


if __name__ == "__main__":
    main()


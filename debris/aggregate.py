"""Aggregate only complete, comparable five-seed results. No implicit missing runs."""
from pathlib import Path
from statistics import mean, stdev
import sys
from .prepare import atomic
from .report import read, report
from .run import HORIZONS


def aggregate(folder, mode="persistence"):
    seeds = [folder/f"seed{i}" for i in range(5)]
    reports = []
    previous = None
    for seed, path in enumerate(seeds):
        cfg = read(path/"fixed/manifest.json")
        if cfg.pop("seed") != seed or cfg["fold"] != folder.name:
            raise ValueError("wrong seed or fold")
        if previous is not None and cfg != previous:
            raise ValueError("incompatible seed settings")
        previous = cfg
        reports.append(report(path,mode))
    table = {}
    for h in map(str,HORIZONS):
        rows = [r["metrics"][h] for r in reports]
        if any(set(row)!=set(rows[0]) for row in rows):
            raise ValueError("missing variants across seeds")
        table[h] = {}
        for model in rows[0]:
            values = [row[model] for row in rows]
            entry = dict(pairs=[v["pairs"] for v in values],counts=[v["counts"] for v in values])
            if all(entry["pairs"]):
                for key in ("median_km","mean_km","median_delta_km"):
                    series = [v[key] for v in values]
                    entry[key] = dict(mean=mean(series),sample_sd=stdev(series),seeds=series)
            table[h][model] = entry
    data = dict(mode=mode,metrics=table,pilot_gates=[r["gate"] for r in reports])
    atomic(folder/f"aggregate-{mode}.json",data)
    return data


if __name__ == "__main__":
    aggregate(Path(sys.argv[1]),*sys.argv[2:])

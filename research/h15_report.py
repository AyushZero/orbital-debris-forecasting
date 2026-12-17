"""Audit matched comparisons, window-level coverage and miss severity."""
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

from research import h12
from research.h12_report import replay
from research.h15 import ROOT, digest, load, log, read, save_csv, seal, verify
from research.h15_model import observations, predict, verify_freeze
from research.rolling_audit import measure
from research.rolling_eval import col


def metrics(error, radius):
    excess = np.maximum(error - radius, 0)
    return dict(**measure(error, radius), mean_excess=float(excess.mean()),
                mean_miss_excess=float(excess[excess > 0].mean()) if (excess > 0).any() else "")


def run():
    verify(ROOT / "protocol.json")
    manifest = verify_freeze()
    groups = read(ROOT / "selected.json")["groups"]
    batches = {}
    receipts, availability = [], []
    for year in (2024, 2025):
        folder = ROOT / str(year)
        verify(folder / "forecast-inputs.json")
        for group in groups:
            batch = observations(group, year)
            batches[year, group] = batch
            counts = Counter(row["status"] for row in load(folder / f"{group}.csv"))
            availability.append(dict(year=year, group=group, ids=len({r["id"] for r in batch}),
                                     **{k: counts[k] for k in ("absent", "stale", "short", "missing", "invalid", "ok")}))
        rows = [row for group in groups for row in batches[year, group]]
        with patch.object(h12, "OUT", ROOT):
            receipts.append(replay(year, rows, h12.tracks(year)))
        log(f"H15f Replayed {len(rows)} comparisons for {year}.")

    windows, summaries, files = [], [], []
    for group in groups:
        test = batches[2025, group]
        days = col(test, "day")
        error = col(test, "sgp4")
        methods = predict(group, batches[2024, group], test, manifest)
        detail = ROOT / f"{group}-predictions.csv"
        save_csv(detail, [dict(id=row["id"], day=row["day"], epoch=row["epoch"], error=error[i],
                               **{m: x[i] for m, x in methods.items()}) for i, row in enumerate(test)])
        files.append(detail)
        for name, radius in methods.items():
            assert np.isfinite(radius).all() and (radius > 0).all()
            subsets = []
            for day in np.unique(days):
                mask = days == day
                subsets.append(dict(group=group, method=name, day=int(day),
                                    factor=float((radius[mask] / methods["bstar_ml"][mask]).mean()),
                                    **metrics(error[mask], radius[mask])))
            windows.extend(subsets)
            summary = metrics(error, radius)
            summaries.append(dict(group=group, method=name, **summary, gap=abs(summary["coverage"] - .9),
                                  **window_stats(subsets)))

    metrics_to_average = ("coverage", "gap", "loss", "median_km", "mean_excess",
                          "minimum", "below80", "minimum10", "below80_10")
    macro = [dict(method=name, **averages([r for r in summaries if r["method"] == name],
                                        metrics_to_average)) for name in methods]
    omission = [dict(omitted=group, method=name, **averages(
        [r for r in summaries if r["method"] == name and r["group"] != group], metrics_to_average))
        for group in groups for name in methods] if len(groups) > 1 else []
    for name, data in dict(summary=summaries, windows=windows, macro=macro, availability=availability,
                           replay=receipts, leave_one_launch_out=omission).items():
        if data:
            path = ROOT / f"{name}.csv"
            save_csv(path, data)
            files.append(path)
    seal(ROOT / "complete.json", dict(script=digest(Path(__file__)), models=digest(ROOT / "freeze.json"),
                                     tables={p.name: digest(p) for p in files}))


def window_stats(rows):
    coverage = np.array([r["coverage"] for r in rows])
    ample = coverage[[r["n"] >= 10 for r in rows]]
    return dict(minimum=coverage.min(), below80=(coverage < .8).mean(),
                minimum10=ample.min() if len(ample) else np.nan,
                below80_10=(ample < .8).mean() if len(ample) else np.nan)


def averages(rows, keys):
    return {key: float(np.nanmean([r[key] for r in rows])) for key in keys}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        run()

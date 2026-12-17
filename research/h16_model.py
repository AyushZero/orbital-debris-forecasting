"""Shared adjustments using only completed days and matured past windows."""
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits
from research import h15_model as old
from research.h16 import ROOT, DATES, read, digest, seal, verify, log, h12


def observations(group, year):
    with patch.object(old, "ROOT", ROOT):
        return old.observations(group, year)


def verify_freeze():
    with patch.object(old, "ROOT", ROOT):
        return old.verify_freeze()


def factors(day, history, weather):
    boundary = int(h12.utc(2025) / 86400) + day
    flux = np.array([weather[str(t)][0] for t in range(boundary-31, boundary-3)])
    assert np.all(flux > 0)
    solar = np.clip(np.sqrt(flux[:-7].mean() / flux[-7:].mean()), 1., 1.15)
    eligible = [r for r in history if r["last"] <= (boundary-8)*86400]
    previous = eligible[-1] if eligible else None
    rates = previous["rates"] if previous else []
    shared = np.clip(np.exp(.90-np.median(rates)),1.,1.15) if len(rates)>=3 else 1.
    return dict(day=day, solar=solar, shared=shared, joint=solar*shared,
                prior_day=previous["day"] if previous else "", groups=len(rates),
                last_epoch=previous["last"] if previous else "", last_weather_day=boundary-4)


def predictions(batches, manifest):
    weather = read(h12.CLEAN / "weather.json")
    groups = list(manifest["anchors"])
    output = {}
    for g in groups:
        test = batches[2025,g]
        output[g] = old.predict(g,batches[2024,g],test,manifest)
        for method in ("solar","shared","joint"):
            output[g][method] = output[g]["feedback"].copy()
    history, adjustments = [], []
    for day in DATES[2025]:
        info = factors(day,history,weather)
        adjustments.append(info)
        rates, targets = [], []
        for g in groups:
            rows = batches[2025,g]
            mask = old.model.col(rows,"day") == day
            if not mask.any():
                continue
            earliest = min(old.model.col(rows,"origin")[mask])
            assert (info["last_weather_day"]+1)*86400 <= earliest
            assert not info["last_epoch"] or info["last_epoch"] <= earliest - 5*86400
            for method in ("solar","shared","joint"):
                output[g][method][mask] *= info[method]
            targets.extend(old.model.col(rows,"epoch")[mask])
            if mask.sum() >= 10:
                error = old.model.col(rows,"sgp4")[mask]
                rates.append(float(np.mean(error <= output[g]["feedback"][mask])))
        if targets:
            history.append(dict(day=day,last=max(targets),rates=rates))
    return output, adjustments


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(ROOT/"protocol.json")
    with threadpool_limits(limits=1), patch.object(old,"ROOT",ROOT), patch.object(
            old,"log",lambda message: log(message.replace("H15","H16"))):
        old.freeze()

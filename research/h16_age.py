"""Perturb one model input. Keep actual TLE, target and all other features fixed."""
import numpy as np
from threadpoolctl import threadpool_limits
from research.h16_diagnose import ROOT, AFFECTED, save_csv, OLD, load
from research.h15_model import observations, original_radius


def main():
    rows = []
    for group in AFFECTED:
        previous = observations(group, 2024)
        query = [r for r in observations(group, 2025) if r["day"] == "120"]
        table = [r for r in load(OLD / (group+"-predictions.csv")) if r["day"]=="120"]
        assert [r["id"] for r in query] == [r["id"] for r in table]
        actual = original_radius(previous, query)
        np.testing.assert_allclose(actual, [float(r["bstar_ml"]) for r in table])
        alt = original_radius(previous, [dict(r,age=.3) for r in query])
        scale = np.array([float(r["feedback"]) for r in table])/actual
        y = np.array([float(r["error"]) for r in table])
        rows.append(dict(group=group, n=len(y), observed=np.mean(y<=actual*scale),
                         altered=np.mean(y<=alt*scale), median_multiplier=np.median(alt/actual)))
    save_csv(ROOT/"age.csv",rows)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()

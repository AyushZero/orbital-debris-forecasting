"""Paired object-level stability across existing neural ODE seeds."""
import csv
from pathlib import Path
import numpy as np

ROOT = Path("results/simulator-v1")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    with open("results/pilot-compiled-v1/supplement/matched.csv") as f:
        data = list(csv.DictReader(f))
    assert len({r["id"] for r in data}) == len(data) == 135
    rows = []
    for fold in sorted({r["fold"] for r in data}):
        subset = [r for r in data if r["fold"] == fold]
        fixed = np.array([float(r["fixed"]) for r in subset])
        for method in ("density","encoder","joint"):
            x = np.array([[float(r[method+str(i)]) for i in range(5)] for r in subset])
            assert np.isfinite(x).all()
            change = x - fixed[:,None]
            typical = np.median(change,axis=1)
            rows.append(dict(fold=fold, method=method, n=len(x), fixed_km=np.median(fixed),
                typical_km=np.median(fixed+typical), delta_km=np.median(typical),
                all_win=int((change<0).all(axis=1).sum()), all_lose=int((change>0).all(axis=1).sum()),
                typical_win=int((typical<0).sum()), tail_delta_km=np.quantile(typical,.9)))
    with (ROOT/"orbit.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

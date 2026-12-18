"""Paired transverse error on the common successful S09b forecasts."""
from pathlib import Path
from statistics import median
from research.s09_arcs import ROOT, g, load, receipt, save_csv


def main():
    dest = ROOT / "along"
    dest.mkdir(exist_ok=True)
    panels = ("collision", "transfer")
    sources = [ROOT / panel / "scores/complete.json" for panel in panels]
    for source in sources:
        g.verify(source)
    receipt(dest / "inputs.json", sources + [Path(__file__)])
    rows = []
    for panel in panels:
        scores = load(ROOT / panel / "scores/individual.csv")
        for horizon in ("7", "30"):
            by = {(s["id"], s["method"]): s for s in scores if s["horizon"] == horizon}
            methods = ("full", "segmented")
            ids = sorted({k for k, _ in by})
            common = [k for k in ids if all(not int(by[k, m]["failed"]) for m in methods)]
            for method in methods:
                pairs = [(float(by[k, method]["km"]), abs(float(by[k, method]["along"])))
                         for k in common]
                assert all(0 < d and a <= d + 1e-8 for d, a in pairs)
                for group in ("all", "up_to_10000", "over_10000"):
                    subset = [(d, a) for d, a in pairs if group == "all" or
                              (group == "over_10000") == (d > 10000)]
                    rows.append(dict(panel=panel, horizon=horizon, method=method, group=group,
                                     matched=len(ids), n=len(subset),
                                     median_abs_km=median(a for d, a in subset) if subset else None,
                                     median_fraction=median(a/d for d, a in subset) if subset else None))
    save_csv(dest / "transverse.csv", rows)
    receipt(dest / "complete.json", [dest / "inputs.json", dest / "transverse.csv"])


if __name__ == "__main__":
    main()

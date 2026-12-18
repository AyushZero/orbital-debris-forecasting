"""Verify S10a checkpoints and compare methods on paired objects."""
from pathlib import Path
import numpy as np
from research.s10_fit import ROOT, o

METHODS = ("control", "state", "area", "coupled", "checked", "refined")


def bootstrap(values, labels):
    rng = np.random.default_rng(1010)
    idx = np.concatenate([rng.choice(i, (10000, len(i))) for c in sorted(set(labels))
                          for i in [np.flatnonzero(labels == c)]], axis=1)
    med = np.median(values[idx], axis=1)
    return np.quantile(med-med[:, [3]], [.025, .975], axis=0)


def main():
    dest = ROOT/"report"
    dest.mkdir(exist_ok=True)
    prior = Path("results/s09-v1/dev")
    files = [p/(s+".json") for p in (prior, ROOT/"synthetic", ROOT/"dev")
             for s in ("inputs", "complete")]
    for p in files:
        o.g.verify(p)
    o.receipt(dest/"inputs.json", files+[Path(__file__)])
    old = {(r["id"], r["method"]):r for r in o.load(prior/"individual.csv")}
    summary, paired, changes = [], [], []
    for panel in ("synthetic", "dev"):
        audit = o.load(ROOT/panel/"audit.csv")
        data = o.load(ROOT/panel/"individual.csv")
        rows = {(r["id"], r["method"]):r for r in data}
        assert len(rows) == len(data) == len(audit)*6
        for r in audit:
            k = r["id"]
            if panel == "dev":
                for m, before in (("control","raw"), ("coupled","full")):
                    for field in ("days", "km", "area", "dp", "shift", "failed"):
                        np.testing.assert_allclose(float(rows[k,m][field]), float(old[k,before][field]),
                                                   rtol=1e-9, atol=1e-6)
            assert int(r["extra"]) <= 6
            if r["status"] == "ok":
                assert float(r["refined_loss"]) <= float(r["checked_loss"]) <= float(r["raw_loss"])
            else:
                assert len({rows[k,m]["km"] for m in METHODS}) == 1
            for m in METHODS:
                s = rows[k,m]
                if int(s["failed"]):
                    assert float(s["km"]) == o.g.FAIL_KM
                else:
                    np.testing.assert_allclose(np.linalg.norm([float(s[a]) for a in
                                                               ("radial","along","normal")]), float(s["km"]))
            before, after = [float(rows[k,m]["km"]) for m in ("coupled", "refined")]
            changes.append(dict(**r, before=before, after=after, delta=after-before))
        key = "peri" if panel=="synthetic" else "cloud"
        for group in ["all", *sorted({r[key] for r in audit})]:
            sub = [r for r in audit if group=="all" or r[key]==group]
            for m in METHODS:
                scores = [rows[r["id"],m] for r in sub]
                ok = [s for s in scores if not int(s["failed"])]
                km = [float(s["km"]) for s in scores]
                metrics = {a:np.median([abs(float(s[a])) for s in ok]) for a in
                           ("radial","along","normal","phase_rad","drift_rad_day")}
                truth = {}
                if panel=="synthetic":
                    truth = dict(area_mae=np.mean([abs(float(s["area"])-float(s["truth"])) for s in scores]),
                                 p_mae=np.mean([abs(float(s["dp"])+20*int(s["sign"])) for s in scores]))
                summary.append(dict(panel=panel, group=group, method=m, n=len(scores),
                                    median=np.median(km), p90=np.quantile(km,.9), worst=max(km),
                                    failures=len(scores)-len(ok), **metrics,
                                    signed_drift=np.median([float(s["drift_rad_day"]) for s in ok]),
                                    area_mae=truth.get("area_mae"), p_mae=truth.get("p_mae")))
        if panel == "dev":
            x = np.array([[float(rows[r["id"],m]["km"]) for m in METHODS] for r in audit])
            bounds = bootstrap(x, np.array([r["cloud"] for r in audit]))
            for i,m in enumerate(METHODS):
                delta = x[:, i]-x[:, 3]
                paired.append(dict(method=m, delta=np.median(x[:,i])-np.median(x[:,3]),
                                   lower=bounds[0,i], upper=bounds[1,i], wins=sum(delta<0),
                                   ties=sum(delta==0), losses=sum(delta>0)))
    for r in changes:
        for k in ("peri","truth","sign"):
            r.setdefault(k, None)
    for name, table in (("summary",summary),("paired",paired),("changes",changes)):
        o.save_csv(dest/(name+".csv"), table)
    o.receipt(dest/"complete.json", [dest/"inputs.json", *dest.glob("*.csv")])
    o.log("S10a2 verified S09 equivalence, loss checks, fallback and paired reports.")


if __name__ == "__main__":
    main()

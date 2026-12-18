"""Historical H26 diagnostics. Reads frozen forecasts, never fits."""
import sys
from collections import defaultdict, Counter
import numpy as np
from research.h26 import (ROOT, OLD, GROUPS, METHODS, STARTS, SECTORS, YEARS, Path,
                          load, save_csv, digest, verify, seal, build, log)

KEYS = ("coverage", "loss", "radius", "minimum")


def metrics(err, rad):
    delta = err - rad
    return np.column_stack((delta <= 0, np.maximum(.9*delta, -.1*delta), rad))


def cube(indices, values):
    shape = (len(GROUPS), 4, 8)
    counts = np.bincount(indices, minlength=np.prod(shape)).reshape(shape)
    sums = np.zeros(shape + (3,))
    np.add.at(sums.reshape(-1, 3), indices, values)
    if not counts.sum(2).all():
        raise ValueError("Unsupported launch schedule")
    return counts, sums


def estimate(panel, weights):
    n, sums = panel
    den = np.einsum("bt,gst->bgs", weights, n)
    means = np.einsum("bt,gstk->bgsk", weights, sums) / den[..., None]
    cov = np.divide(sums[..., 0], n, out=np.full(n.shape, np.inf), where=n > 0)
    minima = np.where(weights[:, None, None, :] > 0, cov, np.inf).min(3)
    return np.concatenate((means, minima[..., None]), axis=3).mean(2)


def phase(rows, tables):
    for group in GROUPS:
        eligible = [r for r in rows if r["group"] == group and int(r["eligible"])]
        bins = []
        for sector in (*SECTORS, "unknown"):
            sub = [r for r in eligible if r["sector"] == sector]
            matched = [r for r in sub if int(r["matched"])]
            common = [r for r in matched if int(r["valid_pair"]) and float(r["limit"]) <= 24]
            transitions = Counter(r["near_sector"] for r in matched)
            tables["phase"].append(dict(group=group, sector=sector, eligible=len(sub),
                matched=len(matched), common=len(common), exact=sum(int(r["exact"]) for r in sub),
                **{"to_"+k: transitions[k] for k in (*SECTORS, "unknown")},
                **{k: np.mean([float(r[k]) for r in matched]) if matched else ""
                   for k in ("speed", "near_speed")}))
            if sub:
                bins.append((len(sub), matched, common))
        for label, idx, clock in (("matched",1,"original"), ("common",2,"original"), ("fixed",2,"fixed")):
            for method in METHODS:
                supported = all(b[idx] for b in bins)
                value = sum(b[0]*np.mean([float(r[clock]) <= float(r[method]) for r in b[idx]])
                            for b in bins)/len(eligible) if supported and eligible else ""
                tables["standardized"].append(dict(group=group, sample=label, method=method,
                                                  eligible_phase_weighted_coverage=value))


def scores(year, rows, tables):
    phase(rows, tables)
    matched = [r for r in rows if int(r["matched"])]
    panels = {}
    for hours in (0, 12, 24, 48):
        available = [r for r in rows if int(r["valid_pair"]) and float(r["limit"]) <= hours]
        sub = [r for r in available if int(r["matched"])] if hours else matched
        idx = np.array([(GROUPS.index(r["group"])*4 + STARTS.index(int(r["start"])))*8
                        + (int(r["day"])-int(r["start"]))//40 for r in sub])
        def col(k):
            return np.array([float(r[k]) for r in sub])
        for method in METHODS:
            rad = col(method)
            if hours:
                sep = col("separation")
                tables["agreement"].append(dict(hours=hours, method=method, n=len(sub),
                    unscored=len(available)-len(sub), median=np.median(sep), p90=np.quantile(sep,.9),
                    ratio=np.median(sep/rad), ratio90=np.quantile(sep/rad,.9),
                    disagree=np.mean((col("left") <= rad) != (col("right") <= rad))))
            for clock in (("original","near_fixed","left","right","midpoint","fixed") if hours else ("original",)):
                panel = cube(idx, metrics(col(clock), rad))
                n, sums = panel
                point = estimate(panel, np.ones((1,8)))[0].mean(0)
                meta = dict(hours=hours, method=method, clock=clock)
                tables["summary"].append(dict(**meta, n=len(sub), empty=int((n==0).sum()),
                                               **dict(zip(KEYS,point))))
                if hours in (0,24) and clock in ("original","fixed"):
                    panels[method,clock] = panel
                    for (g,s,t), count in np.ndenumerate(n):
                        day = STARTS[s]+40*t
                        tables["windows"].append(dict(**meta, group=GROUPS[g], day=day, n=count,
                            **dict(zip(KEYS[:3], sums[g,s,t]/count if count else [""]*3))))
    if year in YEARS:
        for r in load(OLD/"comparison.csv"):
            if int(r["year"])==year and r["unit"]=="all" and r["scope"]=="primary" and r["method"] in METHODS:
                replay = next(x for x in tables["summary"] if not x["hours"] and x["method"]==r["method"])
                np.testing.assert_allclose([replay[k] for k in (*KEYS,"n")],
                                           [float(r[k]) for k in (*KEYS,"n")], atol=1e-9, rtol=0)
    return panels


def run(year):
    folder = ROOT/str(year)
    dest = folder/"analysis"
    dest.mkdir(exist_ok=True)
    receipt = dest/"complete.json"
    inputs = [ROOT/"inputs.json", folder/"complete.json", *(folder/(g+".json") for g in GROUPS)]
    for p in inputs:
        verify(p)
    if receipt.exists():
        verify(receipt)
        return
    rows = [r for g in GROUPS for r in load(folder/(g+".csv"))]
    tables = defaultdict(list)
    panels = scores(year, rows, tables)
    for name, data in tables.items():
        save_csv(dest/(name+".csv"), data)
    from research.h26_ranges import intervals
    save_csv(dest/"intervals.csv", intervals(panels))
    files = [*inputs, Path(__file__), Path("research/h26_ranges.py"), *dest.glob("*.csv")]
    seal(receipt, {p.as_posix():digest(p) for p in files})
    verify(receipt)
    log(f"H26d {year} verified panels, phase, clocks, sensitivities and paired intervals.")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    if sys.argv[1:] == ["2026"]:
        verify(OLD/"transfer/complete.json")
        build(2026)
        run(2026)
    elif len(sys.argv)==1:
        for y in YEARS:
            run(y)
    else:
        raise ValueError("Omit year for historical run or specify 2026")

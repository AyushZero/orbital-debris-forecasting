"""Conditional comparisons on one previously studied collision event."""
from pathlib import Path
import numpy as np
from research.s13_score import DEST, ROOT, FIT, BASE, ENSEMBLES, ALL, o

OUT = ROOT/"report"


def draws(labels):
    rng = np.random.default_rng(1313)
    parts = []
    for c in sorted(set(labels)):
        ix = np.flatnonzero(labels==c)
        parts.append(rng.choice(ix,(10000,len(ix))))
    return np.hstack(parts)


def compare(a,b,idx):
    delta = np.median(a[idx],axis=1)-np.median(b[idx],axis=1)
    low,high = np.quantile(delta,[.0125,.9875])
    return dict(delta=np.median(a)-np.median(b),lower=low,upper=high,
                wins=sum(a<b),ties=sum(a==b),losses=sum(a>b))


def main():
    OUT.mkdir(exist_ok=True)
    files = [p/(s+".json") for p in (FIT,DEST) for s in ("inputs","complete")]
    for p in files:
        o.g.verify(p)
    o.receipt(OUT/"inputs.json",files+[Path(__file__)])
    coverage = o.load(DEST/"coverage.csv")
    scores = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):r for r in scores}
    assert len(by)==len(scores)
    summary,paired,changes = [],[],[]
    expected = 0
    for h in (1,3,7,30):
        panel = [r for r in coverage if int(r["day"+str(h)])]
        labels = np.array([r["cloud"] for r in panel])
        idx = draws(labels)
        methods = BASE+ENSEMBLES if h==30 else ALL
        expected += len(panel)*len(methods)
        values = {}
        for m in methods:
            rows = [by[r["id"],h,m] for r in panel]
            x = values[m] = np.array([float(r["km"]) for r in rows])
            failed = np.array([int(r["failed"]) for r in rows],dtype=bool)
            assert np.isfinite(x).all() and np.all(x[failed]==o.g.FAIL_KM)
            groups = {"all":np.arange(len(panel))}
            for field in ("cloud","status"):
                for tag in sorted({r[field] for r in panel}):
                    groups[tag] = np.array([i for i,r in enumerate(panel) if r[field]==tag])
            for tag,ids in groups.items():
                y = x[ids]
                valid = [abs(float(rows[i]["along"])) for i in ids if not failed[i]]
                summary.append(dict(horizon=h,method=m,group=tag,n=len(y),median=np.median(y),
                                    p90=np.quantile(y,.9),mean=np.mean(y),maximum=max(y),
                                    failed=sum(failed[ids]),extreme=sum((y>10000)&~failed[ids]),
                                    along=np.median(valid) if valid else None))
        for m in methods:
            refs = ["coupled"]
            if m.startswith("long-") and m in ENSEMBLES:
                refs.append(m.replace("long-","short-"))
            for ref in refs:
                a,b = values[m],values[ref]
                i = int(np.argmin(a-b))
                keep = np.arange(len(a))!=i
                paired.append(dict(horizon=h,method=m,ref=ref,**compare(a,b,idx),
                                   best_id=panel[i]["id"],mean_delta=np.mean(a-b),
                                   without_best_median=np.median(a[keep])-np.median(b[keep]),
                                   without_best_mean=np.mean((a-b)[keep])))
        for i,r in enumerate(panel):
            changes.append(dict(id=r["id"],cloud=r["cloud"],status=r["status"],horizon=h,
                                **{m:values[m][i] for m in BASE+ENSEMBLES}))
    assert expected==len(scores)
    points = {(r["horizon"],r["method"]):r for r in summary if r["group"]=="all"}
    decision = {}
    for m,h,ref in (("short-joint",3,"coupled"),("long-joint",7,"short-joint")):
        contrast = next(r for r in paired if (r["horizon"],r["method"],r["ref"])==(h,m,ref))
        checks = dict(upper_negative=bool(contrast["upper"]<0),
                      day7=bool(points[7,m]["median"]<=points[7,"coupled"]["median"]))
        for j,b,metrics in ((h,ref,("p90","failed")),(30,"coupled",("median","p90","failed"))):
            for k in metrics:
                checks[f"day{j}_{k}"] = bool(points[j,m][k]<=points[j,b][k])
        decision[m] = dict(advance=all(checks.values()),**checks)
    o.atomic(OUT/"decision.json",decision)
    for name,rows in (("summary",summary),("paired",paired),("changes",changes)):
        o.save_csv(OUT/(name+".csv"),rows)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S13 decisions verified. Short {decision['short-joint']['advance']}, long {decision['long-joint']['advance']}.")


if __name__=="__main__":
    main()

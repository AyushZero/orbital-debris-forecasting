"""Summarize the predeclared S25 development ablations."""
from pathlib import Path
import numpy as np
from research.s25_weighted import ROOT, PANELS, METHODS, o, seal

OUT = ROOT/"report"


def decision(stats,upper):
    checks = dict(negative_upper=bool(upper<0))
    for p in PANELS:
        for metric in ("mean","p90","failed"):
            checks[p+"_"+metric] = bool(stats[p,"both"][metric]<=stats[p,"coupled"][metric])
    return dict(change_default=all(checks.values()),**checks)


def main():
    OUT.mkdir(exist_ok=True)
    paths = [ROOT/"inputs.json",ROOT/"complete.json",*sorted(ROOT.glob("*.sha.json"))]
    for path in paths:
        o.g.verify(path)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    rows = o.load(ROOT/"individual.csv")
    assert len({(r["panel"],r["method"],r["id"]) for r in rows})==len(rows)==1180
    stats,paired = {},[]
    for p in PANELS:
        ref = [r for r in rows if r["panel"]==p and r["method"]=="coupled"]
        labels = np.array([r["cloud"] for r in ref])
        rng = np.random.default_rng(2525)
        groups = [np.flatnonzero(labels==c) for c in sorted(set(labels))]
        idx = np.hstack([rng.choice(g,(10000,len(g))) for g in groups])
        for m in METHODS:
            rec = [r for r in rows if r["panel"]==p and r["method"]==m]
            assert [r["id"] for r in rec]==[r["id"] for r in ref]
            x = np.array([float(r["km"]) for r in rec])
            fail = np.array([int(r["failed"]) for r in rec],bool)
            assert np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
            stats[p,m] = dict(panel=p,method=m,n=len(x),median=np.median(x),mean=x.mean(),
                              p90=np.quantile(x,.9),failed=fail.sum(),extremes=((x>10000)&~fail).sum(),
                              adjusted=sum(int(r["downweighted"])>0 for r in rec))
            if m=="coupled":
                y = x
                continue
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
            paired.append(dict(panel=p,method=m,delta=np.median(x)-np.median(y),lower=lo,upper=hi,
                        wins=sum(x<y),ties=sum(x==y),losses=sum(x>y),
                        best=ref[np.argmin(x-y)]["id"],best_km=min(x-y),
                        worst=ref[np.argmax(x-y)]["id"],worst_km=max(x-y)))
            if p=="full" and m=="both":
                upper = hi
    result = decision(stats,upper)
    o.atomic(OUT/"decision.json",result)
    o.save_csv(OUT/"summary.csv",list(stats.values()))
    o.save_csv(OUT/"paired.csv",paired)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S25a weighted comparison sealed. Change default {result['change_default']}.")


if __name__=="__main__":
    main()

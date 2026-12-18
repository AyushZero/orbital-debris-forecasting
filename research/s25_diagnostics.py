"""Post hoc description of bound saturation and fallback, S25 development only."""
import numpy as np
from research.s25_weighted import ROOT, o


def group(r):
    if r["status"]!="ok":
        return "fallback"
    p = [float(r[k]) for k in ("shift","dp","area")]
    at = [np.isclose(v,b,atol=1e-10,rtol=1e-9).any()
          for v,b in zip(p,((-3000,3000),(-60,60),(.008,.2)))]
    return ("interior","one","two","three")[sum(at)]


def main():
    o.g.verify(ROOT/"complete.json")
    rows = [r for r in o.load(ROOT/"individual.csv")
            if r["panel"]=="full" and r["method"]=="coupled"]
    assert len(rows)==105
    summary = []
    for category in ("interior","one","two","three","fallback"):
        subset = [r for r in rows if group(r)==category]
        if not subset:
            continue
        x = np.array([float(r["km"]) for r in subset])
        failed = sum(int(r["failed"]) for r in subset)
        summary.append(dict(group=category,n=len(x),median=np.median(x),
                            p90=np.quantile(x,.9),failed=failed,
                            completed_above_10000=int((x>10000).sum())-failed))
    o.save_csv(ROOT/"diagnostics.csv",summary)


if __name__=="__main__":
    main()

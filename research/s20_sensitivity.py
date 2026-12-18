"""S20 post hoc influence audit. No changes to primary comparisons."""
from pathlib import Path
import numpy as np
from research.s20_report import ROOT, OUT, o, seal, bootstrap

DEST = ROOT/"sensitivity"


def main():
    DEST.mkdir(exist_ok=True)
    paths = [OUT/"complete.json",OUT/"inputs.json",ROOT/"full/fit/complete.json",
             ROOT/"collision/score/complete.json"]
    for p in paths:
        o.g.verify(p)
    seal(DEST/"inputs.json",paths+[Path(__file__)])
    earlier = {(r["id"],r["method"]):r for r in o.load(ROOT/"collision/score/individual.csv")}
    checked = 0
    for r in o.load(ROOT/"full/fit/choices.csv"):
        if r["method"]!="selected":
            continue
        for m in ("wide","coupled"):
            prev = earlier[r["id"],m]
            assert prev["status"]==r["inner"]
            if r["inner"]=="ok":
                assert prev["origin"]==r["inner_end"]
                assert float(prev["km"])==float(r["inner_"+m])
                checked += 1
        if r["choice"]=="wide":
            assert r["status"]==r["inner"]=="ok"
            assert float(r["inner_wide"])<float(r["inner_coupled"])
    assert checked==202
    data = o.load(OUT/"changes.csv")
    loo,summary = [],[]
    for panel in ("collision","full"):
        rows = [r for r in data if r["panel"]==panel]
        assert len(rows)==105
        idx = bootstrap(np.array([r["group"] for r in rows]))
        for ref in ("coupled","wide")+(("s13",) if panel=="full" else ()):
            x,y = [np.array([float(r[m]) for r in rows]) for m in ("selected",ref)]
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
            days = [float(r["days"]) for r in rows]
            summary.append(dict(panel=panel,ref=ref,delta=np.median(x)-np.median(y),
                                lower=lo,upper=hi,wins=sum(x<y),ties=sum(x==y),losses=sum(x>y),
                                earliest=min(days),median_days=np.median(days),latest=max(days)))
            for i,r in enumerate(rows):
                a,b = np.delete(x,i),np.delete(y,i)
                loo.append(dict(panel=panel,ref=ref,omitted=r["id"],median=np.median(a)-np.median(b),
                                mean=np.mean(a-b),p90=np.quantile(a,.9)-np.quantile(b,.9)))
    o.save_csv(DEST/"paired.csv",summary)
    o.save_csv(DEST/"influence.csv",loo)
    seal(DEST/"complete.json",[DEST/"inputs.json",DEST/"paired.csv",DEST/"influence.csv"])
    o.log("S20b2 checked 202 inner scores, saved 525 leave-one-out contrasts.")


if __name__=="__main__":
    main()

"""S08 comparison with conditional object and calendar-block intervals."""
import sys
from pathlib import Path
import numpy as np
from research.s08_prefix import METHODS,ROOT,DAY,load,g,receipt,save_csv,log
from research.s07_report import compare


def weeks(groups,origins):
    # Resample entire UTC Monday weeks, keeping the two collision clouds together.
    labels = [((np.array(t)//DAY+3)//7).astype(int) for t in origins]
    keys = np.unique(np.concatenate(labels))
    if len(keys)<2:
        return 1,None,None
    rng = np.random.default_rng(809)
    samples = rng.integers(0,len(keys),(10000,len(keys)))
    counts = np.zeros((len(samples),len(keys)),dtype=int)
    np.add.at(counts,(np.arange(len(samples))[:,None],samples),1)
    deltas = []
    valid = np.ones(len(counts),dtype=bool)
    for x,w in zip(groups,labels):
        weights = counts[:,np.searchsorted(keys,w)]
        n = weights.sum(1)
        valid &= n>0
        med = []
        for v in x.T:
            order = v.argsort()
            cum = np.cumsum(weights[:,order],axis=1)
            lo = (cum<((n+1)//2)[:,None]).sum(1)
            hi = (cum<(n//2+1)[:,None]).sum(1).clip(max=len(v)-1)
            med.append((v[order[lo]]+v[order[hi]])/2)
        deltas.append(med[1]-med[0])
    bounds = np.quantile(np.mean(deltas,axis=0)[valid],[.025,.975])
    return len(keys),int(valid.sum()),bounds


def metrics(rows):
    km = np.array([float(r["km"]) for r in rows])
    good = [r for r in rows if r["failed"]=="0"]
    areas = np.array([float(r["area"]) for r in rows])
    return dict(n=len(rows),median=np.median(km),p90=np.quantile(km,.9),mean=km.mean(),
                failed=len(rows)-len(good),extreme=sum(float(r["km"])>10000 for r in good),
                along=np.median([abs(float(r["along"])) for r in good]) if good else None,
                area=np.median(areas),upper=int(np.isclose(areas,.2).sum()),lower=int(np.isclose(areas,.002).sum()))


def main(panel):
    base = ROOT/panel
    folder = base/"report"
    folder.mkdir(exist_ok=True)
    files = [Path(__file__),Path("research/s07_report.py")]
    for sub in ("model","prefix","scores"):
        for name in ("inputs","complete"):
            p = base/sub/(name+".json")
            g.verify(p)
            files.append(p)
    audit = load(base/"prefix/audit.csv")
    clouds = sorted({r["cloud"] for r in audit})
    table = load(base/"scores/individual.csv")
    coverage = load(base/"scores/coverage.csv")
    assert len(audit)==len(coverage)
    summary,pairs,strata = [],[],[]
    for h in ("7","30"):
        by = {(r["id"],r["method"]):r for r in table if r["horizon"]==h}
        available = [r for r in audit if (r["id"],"fixed") in by]
        assert len(by)==len(available)*len(METHODS)
        assert len(available)==sum(int(r["match"+h]) for r in coverage)
        for r in available:
            group = [by[r["id"],m] for m in METHODS]
            assert len({s["epoch"] for s in group})==1
            for s in group:
                assert .002-1e-10<=float(s["area"])<=.2+1e-10
                if s["failed"]=="1":
                    assert float(s["km"])==g.FAIL_KM
                else:
                    np.testing.assert_allclose(float(s["km"]),np.linalg.norm(
                        [float(s[k]) for k in ("radial","along","normal")]))
        supported = [r for r in available if int(r["donors"])>=3 and r["status"]=="ok"]
        for name,sub in (("all",available),("supported",supported)):
            ids = [[r["id"] for r in sub if r["cloud"]==c] for c in clouds]
            if not all(ids):
                continue
            for m in METHODS:
                stats = [metrics([by[k,m] for k in batch]) for batch in ids]
                for c,v in zip(clouds,stats):
                    summary.append(dict(horizon=h,sample=name,cloud=c,method=m,**v))
                total = metrics([by[r["id"],m] for r in sub])
                for col in ("median","p90"):
                    total[col] = np.mean([v[col] for v in stats])
                summary.append(dict(horizon=h,sample=name,cloud="macro",method=m,**total))
            for m,ref in (("individual","shared"),("individual","state"),("individual","selector"),
                          ("individual","neutral"),("individual","fixed"),("pooled","shared"),("shared","state")):
                groups = [np.array([[float(by[k,mode]["km"]) for mode in (ref,m)] for k in batch]) for batch in ids]
                point,bounds = compare(groups,808)
                x = np.vstack(groups)
                extra = {}
                if m=="individual" and ref=="shared":
                    n,v,ci = weeks(groups,[[float(by[k,m]["origin"]) for k in batch] for batch in ids])
                    if ci is not None:
                        extra = dict(weeks=n,valid=v,week_lower=ci[0],week_upper=ci[1])
                for j,key in enumerate(("median","p90")):
                    pairs.append(dict(horizon=h,sample=name,method=m,reference=ref,metric=key,
                                      delta=point[j,1]-point[j,0],lower=bounds[0,j],upper=bounds[1,j],
                                      wins=sum(x[:,1]<x[:,0]),ties=sum(x[:,1]==x[:,0]),losses=sum(x[:,1]>x[:,0]),
                                      **(extra if j==0 else {})))
        for name,fn in (("low",lambda r:float(r["perigee"])<500),
                        ("high_curvature",lambda r:abs(float(r.get("curvature") or 0))>5),
                        ("angle",lambda r:r["status"]=="angle"),
                        ("few_donors",lambda r:int(r["donors"])<3)):
            for m in METHODS:
                rows = [by[r["id"],m] for r in available if fn(r)]
                if rows:
                    strata.append(dict(horizon=h,group=name,method=m,**metrics(rows)))
    for key,items in (("summary",summary),("pairs",pairs),("strata",strata)):
        path = folder/(key+".csv")
        save_csv(path,items)
        files.append(path)
    receipt(folder/"complete.json",files)
    log(f"S08 {panel} summaries, strata and paired intervals verified.")


if __name__=="__main__":
    main(sys.argv[1])

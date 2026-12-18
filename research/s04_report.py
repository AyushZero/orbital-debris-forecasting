"""Paired S04 metrics, conditional on observed targets and fitted models."""
import numpy as np
from research.s04_fit import ROOT, Path, data, load, digest, save_csv, seal, g, log

DEST = ROOT/"scores"
METHODS = ("fixed","encoder","joint","scalar","median","control","tail","sgp4")


def metric(x):
    return np.quantile(x,[.5,.9],axis=-1).mean(axis=-1)


def compare(x,y,draw):
    point = metric(x)-metric(y)
    clouds = np.arange(x.shape[0])[None,:,None]
    delta = metric(x[clouds,draw])-metric(y[clouds,draw])
    return point,np.quantile(delta,[.025,.975],axis=1)


def main():
    for receipt in (ROOT/"inputs.json",ROOT/"frozen.json",DEST/"inputs.json",DEST/"complete.json"):
        g.verify(receipt)
    rows = load(DEST/"individual.csv")
    by = {(r["id"],r["method"]):r for r in rows}
    assert len(by)==len(rows)==576
    summary,contrasts,errors = [],[],{}
    selections = load(ROOT/"choices.csv")
    for method in METHODS:
        block = [[by[r["id"],method] for r in selections if r["cloud"]==c] for c in data.EARLY]
        x = np.array([[float(r["km"]) for r in group] for group in block])
        assert x.shape==(3,24) and np.isfinite(x).all()
        errors[method] = x
        for c,group in [*zip(data.EARLY,block),("macro",sum(block,[]))]:
            valid = [r for r in group if not int(r["failed"]) and r["radial"]]
            med,p90 = metric(x) if c=="macro" else np.quantile([float(r["km"]) for r in group],[.5,.9])
            summary.append(dict(method=method,cloud=c,n=len(group),median=med,p90=p90,
                failed=sum(int(r["failed"]) for r in group),
                **{k:np.median([abs(float(r[k])) for r in valid]) if valid else ""
                   for k in ("radial","along","normal")}))
    draw = np.random.default_rng(401).integers(0,24,(10000,3,24))
    for method in ("tail","control","joint","encoder"):
        for ref in ("control","fixed","scalar","median","sgp4"):
            if method==ref:
                continue
            x,y = errors[method],errors[ref]
            diff,bounds = compare(x,y,draw)
            for j,key in enumerate(("median","p90")):
                contrasts.append(dict(method=method,reference=ref,metric=key,delta=diff[j],
                    lower=bounds[0,j],upper=bounds[1,j],wins=int((x<y).sum()),
                    ties=int((x==y).sum()),losses=int((x>y).sum())))
    save_csv(ROOT/"summary.csv",summary)
    save_csv(ROOT/"contrasts.csv",contrasts)
    files = [Path(__file__),DEST/"complete.json",ROOT/"summary.csv",ROOT/"contrasts.csv"]
    seal(ROOT/"report.json",{p.as_posix():digest(p) for p in files})
    log("S04e Saved equal-cloud metrics, component diagnostics and paired 10,000-draw ranges.")


if __name__=="__main__":
    main()

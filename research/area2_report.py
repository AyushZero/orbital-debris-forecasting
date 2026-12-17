"""Audit frozen 30-day forecasts. Run from the project root with assertions enabled."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import numpy as np
from research.adaptation_audit import intervals

ROOT = Path("results/area-v2")
OUT = ROOT/"report"
METHODS = "prior fixed encoder joint sgp4 shared scalar ensemble guard_scalar guard_ensemble".split()


def index(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    result = {r["id"]:r for r in rows}
    assert len(result)==len(rows)>0, path
    return result


def save(name, rows):
    path = OUT/(name+".csv")
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def verify_rollout(stage,k,row,methods):
    item=json.loads((ROOT/stage/(k+".json")).read_text())
    assert item["id"]==k and float(item["epoch"])==float(row["epoch"])
    for m in methods:
        assert item["errors"][m]==(float(row[m]) if row[m] else None)
        assert .002-1e-12 <= item["areas"][m] <= .2+1e-12
    return item["areas"]


def contrast(event,model,baseline,x,y):
    valid = np.isfinite(x)&np.isfinite(y)
    a,b = x[valid],y[valid]
    lo,hi = intervals(a,b)
    return dict(event=event,model=model,baseline=baseline,n=len(a),wins=int(sum(b<a)),
                ties=int(sum(a==b)),median=np.median(b),reference=np.median(a),
                difference=np.median(b)-np.median(a),low=lo,high=hi,
                median_paired_change=np.median(b-a))


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for stage,n in zip(("grid","evaluation","guard","holdout"),(288,806,806,95)):
        assert json.loads((ROOT/stage/"complete.json").read_text())["n"]==n
    est = index(ROOT/"estimates.csv")
    ids = index(ROOT/"selection.csv")
    grid = index(ROOT/"grid/scores.csv")
    test = index(ROOT/"evaluation/scores.csv")
    guard = index(ROOT/"guard/scores.csv")
    late = index(ROOT/"holdout/scores.csv")
    assert est.keys()==ids.keys() and test.keys()==guard.keys()
    assert Counter(r["split"] for r in ids.values())==dict(fit=240,validation=48,evaluation=806)
    assert set(test)=={k for k in ids if ids[k]["split"]=="evaluation"}
    assert set(grid)==set(ids)-set(test) and not set(late)&set(ids)
    with Path("results/resurs-late-426d/eligibility.csv").open(newline="") as f:
        eligible={r["id"]:r for r in csv.DictReader(f) if r["horizon"]=="30" and r["status"]=="eligible"}
    assert late.keys()==eligible.keys()
    assert max(float(grid[k]["epoch"]) for k in grid)<min(float(r["origin"]) for r in
        [*(ids[k] for k in test),*eligible.values()])
    for k,r in ids.items():
        assert all(est[k][f]==v for f,v in r.items())
        score = (grid if k in grid else test)[k]
        assert all(score[f]==r[f] for f in ("epoch","split","cloud"))
        if k in test:
            assert guard[k]["epoch"]==r["epoch"]
            score.update(guard[k])
            areas=verify_rollout("evaluation",k,score,("prior","ensemble","scalar","shared"))
            assert all(float(est[k][m])==v for m,v in areas.items())
            verify_rollout("guard",k,score,("guard_scalar","guard_ensemble"))
        seeds = np.array([float(est[k][f"seed{i}"]) for i in range(5)])
        assert abs(np.exp(np.log(seeds).mean())-float(est[k]["ensemble"]))<1e-12
        assert abs(np.clip(4*float(est[k]["prior"]),.002,.2)-float(est[k]["scalar"]))<1e-12
    shared=np.median([float(r["ensemble"]) for r in est.values() if r["split"]=="fit"])
    assert all(abs(float(r["shared"])-shared)<1e-12 for r in est.values())
    for k,r in late.items():
        assert r["epoch"]==eligible[k]["epoch"]
        areas=verify_rollout("holdout",k,r,("ensemble","scalar","shared","guard_scalar","guard_ensemble"))
        assert areas["ensemble"]==float(r["area"])
        assert abs(areas["shared"]-shared)<1e-12
        assert abs(areas["scalar"]-np.clip(4*float(r["prior_area"]),.002,.2))<1e-12
        r.update(cloud="resurs-late",prior=r["energy"])
        est[k]=dict(ensemble=r["area"],prior=r["prior_area"])
    coverage,common,contrasts,areas=[],[],[],[]
    scores={**test,**late}
    for event in sorted({r["cloud"] for r in scores.values()}):
        keys=[k for k in scores if scores[k]["cloud"]==event]
        data={m:np.array([float(scores[k][m] or "nan") for k in keys]) for m in METHODS}
        valid=np.isfinite(list(data.values())).all(0)
        row=dict(event=event,attempted=len(keys),common=int(valid.sum()))
        for m,x in data.items():
            assert (x[np.isfinite(x)]>=0).all()
            coverage.append(dict(event=event,method=m,attempted=len(keys),failed=int(sum(~np.isfinite(x))),
                                 common=int(valid.sum()),p90_common_km=np.quantile(x[valid],.9),
                                 max_common_km=x[valid].max()))
            row[m]=np.median(x[valid])
        common.append(row)
        for model in ("ensemble","guard_ensemble","scalar","guard_scalar","shared"):
            for ref in METHODS:
                if model!=ref:
                    contrasts.append(contrast(event,model,ref,data[ref],data[model]))
        a,p=[np.array([float(est[k][v]) for k in keys]) for v in ("ensemble","prior")]
        assert (a>=.002-1e-12).all() and (a<=.2+1e-12).all() and (p>0).all()
        for name,x in (("prior",p),("ensemble",a),("ratio",a/p)):
            q=np.quantile(x,[.05,.5,.95])
            areas.append(dict(event=event,quantity=name,n=len(x),q05=q[0],median=q[1],q95=q[2],
                              near_4x=int(sum(x>=3.95)) if name=="ratio" else ""))
    OUT.mkdir(exist_ok=True)
    for name,rows in zip(("coverage","common","contrasts","areas"),(coverage,common,contrasts,areas)):
        save(name,rows)
    receipt=dict(attempted=len(scores),common=sum(r["common"] for r in common),
                 grid_failed=sum(not r[str(i)] for r in grid.values() for i in range(5)))
    print(receipt)
    paths=[ROOT/name for name in ("estimates.csv","selection.csv","fit-complete.json",
           "grid/scores.csv","evaluation/scores.csv","guard/scores.csv","holdout/scores.csv")]
    paths.extend(OUT/(name+".csv") for name in ("coverage","common","contrasts","areas"))
    receipt["sha256"]={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    tmp=OUT/"complete.tmp"
    tmp.write_text(json.dumps(receipt,indent=2))
    tmp.replace(OUT/"complete.json")


if __name__=="__main__":
    main()

"""S15 conditional paired tests and training-domain replay."""
from pathlib import Path
import numpy as np
import torch
from research.s15_score import DEST,ROOT,ARMS,METHODS,FIT,old,o,fold,ref
from research.s15_data import EXTRA

OUT = ROOT/"report"


def replay():
    net,weather = o.setup()
    failures = []
    for arm in ARMS:
        data = fold(arm)[0]
        choices = {seed:{s["id"]:s for s in o.load(FIT/arm/f"short-joint-{seed}/choices.csv")}
                   for seed in old.SEEDS}
        for r in data:
            if not old.selected(r):
                continue
            start = np.array(r["origin"])
            y = o.elements(torch.tensor(start[1:])).numpy()
            env = o.inputs(net,o.context(weather,start,8.*o.DAY,"persistence"))[0]
            for seed,choice in choices.items():
                p = choice[r["id"]]
                z = y.copy()
                z[0] += float(p["dp"])
                z[5] += float(p["shift"])/np.linalg.norm(start[1:4])
                for h in ("1","3"):
                    if h not in r["targets"]:
                        continue
                    end = r["targets"][h][0]-start[0]
                    try:
                        ref.integrate(z,0.,end,60.,float(p["area"]),env,ref.FIXED,False)
                    except ArithmeticError:
                        left,right = 0.,end
                        while right-left>60:
                            t = (left+right)/2
                            try:
                                ref.integrate(z,0.,t,60.,float(p["area"]),env,ref.FIXED,False)
                                left = t
                            except ArithmeticError:
                                right = t
                        last = ref.integrate(z,0.,left,60.,float(p["area"]),env,ref.FIXED,False)[0]
                        alt = (np.linalg.norm(o.cartesian(torch.tensor(last)).numpy()[:3])-o.R)/1000
                        failures.append(dict(arm=arm,id=r["id"],seed=seed,horizon=h,area=p["area"],
                                             days=right/o.DAY,last_alt_km=alt,status=r["status"]))
    return failures


def bootstrap(labels):
    rng = np.random.default_rng(1515)
    parts = []
    for c in sorted(set(labels)):
        ix = np.flatnonzero(labels==c)
        parts.append(rng.choice(ix,(10000,len(ix))))
    return np.hstack(parts)


def decision(points,upper):
    checks = dict(negative_upper=bool(upper<0))
    for h in (3,30):
        for control in ("matched","s13"):
            for metric in ("mean","p90","failed"):
                checks[f"{control}_{h}_{metric}"] = bool(points[h,"low"][metric]<=points[h,control][metric])
    for h in (7,30):
        checks[f"median_{h}"] = bool(points[h,"low"]["median"]<=points[h,"s13"]["median"])
    return dict(advance=all(checks.values()),**checks)


def main():
    OUT.mkdir(exist_ok=True)
    paths = [d/(s+".json") for d in (FIT,EXTRA,DEST) for s in ("inputs","complete")]
    support = Path("results/s14-v1/support")
    paths.extend([support/"complete.json",DEST/"locked.json"])
    for path in paths:
        o.g.verify(path)
    o.receipt(OUT/"inputs.json",paths+[Path(__file__)])
    peri = {r["id"]:float(r["peri_km"]) for r in o.load(support/"objects.csv")}
    rows = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):r for r in rows}
    assert len(rows)==len(by)
    summary,paired,changes,points = [],[],[],{}
    for h in (1,3,7,30):
        panel = [r for r in rows if int(r["horizon"])==h and r["method"]=="coupled"]
        labels = np.array([r["cloud"] for r in panel])
        idx = bootstrap(labels)
        vs = {}
        for m in METHODS:
            obs = [by[r["id"],h,m] for r in panel]
            v = vs[m] = np.array([float(s["km"]) for s in obs])
            fail = np.array([int(s["failed"]) for s in obs],bool)
            assert np.isfinite(v).all() and np.all(v[fail]==o.g.FAIL_KM)
            groups = {"all":np.ones(len(panel),bool),"below445":np.array([peri[r["id"]]<445 for r in panel]),
                      "rejected":np.array([r["status"]!="ok" for r in panel])}
            groups["accepted"] = ~groups["rejected"]
            groups.update({c:labels==c for c in sorted(set(labels))})
            for group,mask in groups.items():
                if not mask.any():
                    continue
                x = v[mask]
                point = dict(horizon=h,group=group,method=m,n=len(x),median=np.median(x),mean=np.mean(x),
                             p90=np.quantile(x,.9),maximum=max(x),failed=sum(fail[mask]),
                             extreme=sum((x>10000)&~fail[mask]))
                summary.append(point)
                if group=="all":
                    points[h,m]=point
        for i,r in enumerate(panel):
            changes.append(dict(id=r["id"],cloud=r["cloud"],status=r["status"],peri=peri[r["id"]],
                                horizon=h,**{m:v[i] for m,v in vs.items()},delta=vs["low"][i]-vs["matched"][i]))
        for m,control in (("low","matched"),("low","s13"),("matched","s13"),("low-free","matched-free")):
            a,b = vs[m],vs[control]
            lo,hi = np.quantile(np.median(a[idx],1)-np.median(b[idx],1),[.025,.975])
            paired.append(dict(horizon=h,method=m,ref=control,delta=np.median(a)-np.median(b),
                               lower=lo,upper=hi,wins=sum(a<b),ties=sum(a==b),losses=sum(a>b)))
    primary = next(r for r in paired if (r["horizon"],r["method"],r["ref"])==(3,"low","matched"))
    result = decision(points,primary["upper"])
    o.atomic(OUT/"decision.json",result)
    for name,table in (("summary",summary),("paired",paired),("changes",changes),("failures",replay())):
        o.save_csv(OUT/(name+".csv"),table)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S15b matched comparison verified. Advance {result['advance']}.")


if __name__=="__main__":
    main()

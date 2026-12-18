"""S14 matched comparisons. Keep fallback and injected cases distinct."""
from pathlib import Path
import numpy as np
from research.s14_score import ROOT, FIT, DEST, PREV, METHODS, o

OUT = ROOT/"report"


def bootstrap(clouds):
    rng = np.random.default_rng(1414)
    draws = []
    for c in sorted(set(clouds)):
        ids = np.flatnonzero(clouds==c)
        draws.append(rng.choice(ids,(10000,len(ids))))
    return np.hstack(draws)


def decision(points,upper):
    checks = {"negative_upper":bool(upper<0)}
    for h,case,ref,metrics in ((3,"native","guard",("mean","p90","failed")),
                                (3,"perturbed","guard",("p90",)),
                                (7,"native","base",("median","mean","p90","failed")),
                                (30,"native","base",("median","mean","p90","failed"))):
        for metric in metrics:
            checks[f"{case}_{h}_{metric}"] = bool(points[h,case,"candidate"][metric]<=points[h,case,ref][metric])
    return dict(advance=all(checks.values()),**checks)


def main():
    OUT.mkdir(exist_ok=True)
    files = [p/(s+".json") for p in (FIT,PREV,DEST) for s in ("inputs","complete")]+[DEST/"locked.json"]
    for p in files:
        o.g.verify(p)
    o.receipt(OUT/"inputs.json",files+[Path(__file__)])
    coverage = o.load(PREV/"coverage.csv")
    data = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["case"],r["method"]):r for r in data}
    assert len(by)==len(data)
    for r in data:
        if int(r["failed"]):
            assert float(r["km"])==o.g.FAIL_KM
        if r["method"] in ("candidate","guard"):
            ref = "base" if r["case"]=="drop" or r["status"]!="ok" else (
                  "joint" if r["method"]=="candidate" else "clean")
            b = by[r["id"],int(r["horizon"]),r["case"],ref]
            assert all(r[k]==b[k] for k in ("km","shift","dp","area","failed"))
    summary,paired,changes,points = [],[],[],{}
    total = 0
    for h,case in [(h,"native") for h in (1,3,7,30)]+[(3,"drop"),(3,"perturbed")]:
        cases = ["plus","minus"] if case=="perturbed" else [case]
        sample = [r for r in coverage if int(r[f"day{h}"]) and (case=="native" or r["status"]=="ok")]
        total += len(sample)*len(cases)*len(METHODS)
        groups = {"all":sample}
        if case=="native":
            groups["accepted"] = [r for r in sample if r["status"]=="ok"]
            groups["fallback"] = [r for r in sample if r["status"]!="ok"]
        groups["weak"] = [r for r in sample if int(by[r["id"],h,cases[0],"base"]["weak"])]
        for cloud in ("cosmos2251","iridium"):
            groups[cloud] = [r for r in sample if r["cloud"]==cloud]
        values = {}
        for r in sample:
            k = r["id"]
            values[k] = {m:float(np.mean([float(by[k,h,c,m]["km"]) for c in cases])) for m in METHODS}
            changes.append(dict(id=k,horizon=h,case=case,cloud=r["cloud"],status=r["status"],
                                weak=by[k,h,cases[0],"base"]["weak"],**values[k],
                                delta=values[k]["candidate"]-values[k]["guard"]))
        for group,rows in groups.items():
            if not rows:
                continue
            ids = [r["id"] for r in rows]
            for m in METHODS:
                x = np.array([values[k][m] for k in ids])
                obs = [by[k,h,c,m] for k in ids for c in cases]
                point = dict(horizon=h,case=case,group=group,method=m,n=len(x),median=np.median(x),
                             mean=np.mean(x),p90=np.quantile(x,.9),maximum=max(x),
                             failed=sum(int(r["failed"]) for r in obs),
                             extreme=sum(float(r["km"])>10000 and not int(r["failed"]) for r in obs))
                summary.append(point)
                if group=="all":
                    points[h,case,m] = point
                if group not in ("accepted","all"):
                    continue
                idx = bootstrap(np.array([r["cloud"] for r in rows]))
                ref = "guard" if m in ("candidate","guard","base") else "clean"
                b = np.array([values[k][ref] for k in ids])
                lower,upper = np.quantile(np.median(x[idx],axis=1)-np.median(b[idx],axis=1),[.025,.975])
                paired.append(dict(horizon=h,case=case,group=group,method=m,ref=ref,
                                   delta=np.median(x)-np.median(b),lower=lower,upper=upper,
                                   wins=sum(x<b),ties=sum(x==b),losses=sum(x>b),
                                   worst_id=ids[np.argmax(x-b)],worst_change=max(x-b)))
    assert total==len(data)
    primary = next(r for r in paired if (r["case"],r["horizon"],r["group"],r["method"])==
                   ("native",3,"accepted","candidate"))
    result = decision(points,primary["upper"])
    o.atomic(OUT/"decision.json",result)
    for name,table in (("summary",summary),("paired",paired),("changes",changes),
                       ("fallback",[r for r in changes if r["status"]!="ok"])):
        o.save_csv(OUT/(name+".csv"),table)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S14 comparisons checked. Advance {result['advance']}.")


if __name__=="__main__":
    main()

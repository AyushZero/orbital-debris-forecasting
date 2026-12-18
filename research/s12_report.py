"""S12 paired fragment resampling and predeclared decision."""
from pathlib import Path
import numpy as np
from research.s12_score import ROOT, DEST, DATA, FIT, o

OUT = ROOT/"report"


def draws(clouds):
    rng = np.random.default_rng(1212)
    indices = []
    for c in sorted(set(clouds)):
        ids = np.flatnonzero(clouds==c)
        indices.append(rng.choice(ids,(10000,len(ids))))
    return np.hstack(indices)


def main():
    OUT.mkdir(exist_ok=True)
    files = [p/(name+".json") for p in (DATA,FIT,DEST) for name in ("inputs","complete")]
    for path in files:
        o.g.verify(path)
    o.receipt(OUT/"inputs.json",files+[Path(__file__)])
    coverage = o.load(DATA/"coverage.csv")
    table = o.load(DEST/"individual.csv")
    by = {(s["id"],s["method"],int(s["horizon"])):s for s in table}
    methods = sorted({s["method"] for s in table})
    assert len(methods)==11 and len(by)==len(table)
    summaries,paired,changes = [],[],[]
    checks = {}
    for split in ("train","valid"):
        for h in (1,3,7):
            panel = [r for r in coverage if r["split"]==split and int(r[f"day{h}"])]
            keys = [r["id"] for r in panel]
            clouds = np.array([r["cloud"] for r in panel])
            idx = draws(clouds)
            get = lambda m: [by[k,m,h] for k in keys]
            base = np.array([float(s["km"]) for s in get("coupled")])
            bm = np.median(base[idx],axis=1)
            for m in methods:
                rows = get(m)
                km = np.array([float(r["km"]) for r in rows])
                ok = [s for s in rows if not int(s["failed"])]
                assert np.all(np.isfinite(km))
                assert all(float(r["km"])==o.g.FAIL_KM for r in rows if int(r["failed"]))
                median,p90 = np.quantile(km,[.5,.9])
                summary = dict(split=split,horizon=h,method=m,n=len(rows),median=median,
                               p90=p90,maximum=max(km),mean=np.mean(km),failed=len(rows)-len(ok),
                               extreme=sum(float(r["km"])>10000 for r in ok),
                               along=np.median([abs(float(r["along"])) for r in ok]) if ok else None,
                               log_loss=np.mean(np.log1p(km**2)))
                summaries.append(summary)
                low,high = np.quantile(np.median(km[idx],axis=1)-bm,[.025,.975])
                paired.append(dict(split=split,horizon=h,method=m,delta=median-np.median(base),
                                   lower=low,upper=high,wins=sum(km<base),ties=sum(km==base),
                                   losses=sum(km>base)))
                if m=="joint":
                    for s,b in zip(rows,get("coupled")):
                        changes.append(dict(id=s["id"],split=split,horizon=h,cloud=s["cloud"],
                                            status=s["status"],coupled=b["km"],joint=s["km"],
                                            delta=float(s["km"])-float(b["km"]),
                                            **{k:float(s[k])-float(b[k]) for k in ("shift","dp","area")}))
                    if split=="valid" and h==3:
                        checks.update(upper_negative=bool(high<0),p90_ok=bool(p90<=np.quantile(base,.9)),
                                      failures_ok=bool(summary["failed"]<=sum(int(b["failed"]) for b in get("coupled"))))
                    if split=="valid" and h==7:
                        checks["day7_ok"] = bool(median<=np.median(base))
    assert len(checks)==4 and len(changes)*len(methods)==len(table)
    for name,rows in (("summary",summaries),("paired",paired),("changes",changes)):
        o.save_csv(OUT/(name+".csv"),rows)
    o.atomic(OUT/"decision.json",dict(advance=all(checks.values()),**checks))
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S12b2 verified paired scores. Advance {all(checks.values())}.")


if __name__=="__main__":
    main()

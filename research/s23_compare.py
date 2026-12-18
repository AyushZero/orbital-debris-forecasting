"""Score initialized estimates after the per-panel decisions are sealed."""
from pathlib import Path
import numpy as np
from research.s23_initialized import DEST,RUNS,name
from research.s23_report import OUT,stats,compare,momentum
from research.s23_study import EVENTS,ROOT,o,seal,inv

REPORT = ROOT/"comparison"


def measure():
    rows = []
    for job in RUNS:
        s,p,b = job
        data = o.read(ROOT/f"{s}-{p}.json")
        truth = o.read(ROOT/f"{s}-truth.json")
        fits = o.read(DEST/(name(job)+".json"))
        for stage,method in (("independent","robust_free" if b else "independent"),
                             ("shared","robust" if b else "common")):
            for r,t in zip(fits[stage],truth,strict=True):
                assert r["id"]==t["id"]
                end = r.get("position_24h_m")
                if end is None:
                    end = inv.predict(data["parent"],r["delay"],r["dv"],r["area"],[86400.])[0]
                rows.append(dict(panel=p,seed=str(s),method=method,id=str(r["id"]),
                    corrupted=int(p=="contaminated" and r["id"]%4==0),
                    timing_s=abs(r["delay"]-EVENTS[s]),area_pct=100*abs(r["area"]/t["area"]-1),
                    end_m=np.linalg.norm(np.asarray(end)-t["end"]),
                    kick_error=np.linalg.norm(np.array(r["dv"])-t["dv"]),
                    **{k:r[k] for k in ("failed","area_bound","time_bound","rms","nfev","passes")},
                    **{f"dv{i}":v for i,v in enumerate(r["dv"])},mass=t["mass"],
                    fallback=int(stage=="shared" and fits["fallback"])))
    return rows


def main():
    REPORT.mkdir(exist_ok=True)
    paths = [ROOT/"complete.json",ROOT/"locked.json",OUT/"complete.json",
             DEST/"inputs.json",DEST/"complete.json",*sorted(DEST.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(REPORT/"inputs.json",paths+[Path(__file__)])
    old = [r for r in o.load(ROOT/"individual.csv") if r["method"] not in ("known","midpoint")]
    new = measure()
    assert len(old)==len(new)==288
    original,updated = [sum(int(r["failed"]) for r in panel) for panel in (old,new)]
    summary,paired = [],[]
    for p,m in sorted({(r["panel"],r["method"]) for r in new}):
        for s in ("all",*map(str,EVENTS)):
            groups = ("all","damaged","intact") if p=="contaminated" and s=="all" else ("all",)
            for g in groups:
                def subset(data):
                    return [r for r in data if r["panel"]==p and r["method"]==m
                            and s in ("all",r["seed"]) and (g=="all" or int(r["corrupted"])==int(g=="damaged"))]
                a,b = subset(new),subset(old)
                summary.append(dict(panel=p,seed=s,method=m,subset=g,**stats(a),
                              nfev=np.median([r["nfev"] for r in a]),
                              passes=np.median([r["passes"] for r in a]),
                              momentum=momentum(a) if s!="all" else None))
                paired.append(dict(panel=p,seed=s,method=m,subset=g,**compare(a,b)))
                if (p,m,s)==("hourly","common","all"):
                    checks = {key:bool(stats(a)[key]<=1.01*stats(b)[key]) for key in ("end_m","p90_m")}
    result = dict(original=original,initialized=updated,**checks,
                  prefer_initialized=bool(updated<original and all(checks.values())))
    o.atomic(REPORT/"decision.json",result)
    for n,table in (("individual",new),("summary",summary),("paired",paired)):
        o.save_csv(REPORT/(n+".csv"),table)
    seal(REPORT/"complete.json",[REPORT/"inputs.json",REPORT/"decision.json",*REPORT.glob("*.csv")])
    o.log(f"S23 solver comparison. Failures {original} to {updated}. Prefer initialized {result['prefer_initialized']}.")


if __name__=="__main__":
    main()

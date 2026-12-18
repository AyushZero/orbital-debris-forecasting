"""S23 paired estimates and mass-weighted diagnostics."""
from pathlib import Path
import numpy as np
from research.s23_study import ROOT,OLD,EVENTS,PANELS,JOBS,o,seal

OUT = ROOT/"report"


def momentum(rows):
    mass = np.array([float(r["mass"]) for r in rows])
    kicks = np.array([[float(r[f"dv{i}"]) for i in range(3)] for r in rows])
    return np.linalg.norm(mass@kicks)


def stats(rows):
    end = np.array([float(r["end_m"]) for r in rows])
    assert np.isfinite(end).all()
    return dict(n=len(rows),**{k:sum(int(r[k]) for r in rows)
        for k in ("failed","area_bound","time_bound","fallback")},
        **{k:np.median([float(r[k]) for r in rows])
        for k in ("timing_s","kick_error","area_pct","end_m","rms")},
        p90_m=np.quantile(end,.9),max_m=end.max())


def compare(a,b):
    assert [(r["seed"],r["id"]) for r in a]==[(r["seed"],r["id"]) for r in b]
    x,y = stats(a),stats(b)
    delta = np.array([float(s["end_m"])-float(t["end_m"]) for s,t in zip(a,b)])
    return dict(delta_m=x["end_m"]-y["end_m"],delta90_m=x["p90_m"]-y["p90_m"],
                wins=sum(delta<0),ties=sum(delta==0),losses=sum(delta>0),
                failed_change=x["failed"]-y["failed"],worst_m=delta.max())


def prefer(change):
    return bool(change["delta_m"]<0 and change["delta90_m"]<=0 and change["failed_change"]<=0)


def main():
    OUT.mkdir(exist_ok=True)
    paths = [ROOT/"inputs.json",ROOT/"locked.json",ROOT/"complete.json",OLD/"complete.json"]
    for s,p in JOBS:
        folder = ROOT/f"{s}-{p}"
        paths.extend([folder/"complete.json",*sorted(folder.glob("*.sha.json"))])
    for path in paths:
        o.g.verify(path)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    availability = o.load(OLD/"availability.csv")
    assert len(availability)==5896 and not any(int(r["first30"])>=3 for r in availability)
    rows = o.load(ROOT/"individual.csv")
    assert len({(r["seed"],r["id"],r["method"],r["panel"]) for r in rows})==len(rows)==504
    summary,paired,impulse = [],[],[]
    for p in PANELS:
        for seed in ("all",*map(str,EVENTS)):
            part = [r for r in rows if r["panel"]==p and seed in ("all",r["seed"])]
            methods = sorted({r["method"] for r in part})
            for sub in (("all","damaged","intact") if p=="contaminated" else ("all",)):
                packs = {}
                for m in methods:
                    sample = packs[m] = [r for r in part if r["method"]==m and
                               (sub=="all" or int(r["corrupted"])==int(sub=="damaged"))]
                    summary.append(dict(panel=p,seed=seed,subset=sub,method=m,**stats(sample)))
                    if seed!="all" and sub=="all":
                        assert len(sample)==12
                        impulse.append(dict(panel=p,seed=seed,method=m,
                                            residual_kg_m_s=momentum(sample)))
                pairs = [("common","independent"),("common","midpoint"),("common","known")]
                if p=="contaminated":
                    pairs += [("robust","common"),("robust","robust_free")]
                for m,b in pairs:
                    paired.append(dict(panel=p,seed=seed,subset=sub,method=m,ref=b,
                                       **compare(packs[m],packs[b])))
    primary = next(r for r in paired if r["panel"]=="hourly" and r["seed"]=="all"
                   and r["method"]=="common" and r["ref"]=="independent")
    result = dict(prefer_common=prefer(primary))
    o.atomic(OUT/"decision.json",result)
    for name,table in (("summary",summary),("paired",paired),("momentum",impulse)):
        o.save_csv(OUT/(name+".csv"),table)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S23b paired recovery and momentum audit. Prefer common on hourly data {result['prefer_common']}.")


if __name__=="__main__":
    main()

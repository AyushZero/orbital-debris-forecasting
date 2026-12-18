"""S16 paired factorial contrasts on common objects."""
from pathlib import Path
import numpy as np
from research.s16_score import DEST,ROOT,FIT,CELLS,JOBS,o

OUT = ROOT/"report"


def effects(v):
    ll,mm,lm,ml = [v[c] for c in CELLS]
    return dict(population=((ll-ml)+(lm-mm))/2,normalization=((ll-lm)+(ml-mm))/2,
                interaction=(ll-ml)-(lm-mm),LL_ML=ll-ml,LM_MM=lm-mm,LL_LM=ll-lm,
                ML_MM=ml-mm,LL_MM=ll-mm)


def bootstrap(labels):
    rng = np.random.default_rng(1616)
    groups = []
    for c in sorted(set(labels)):
        ix = np.flatnonzero(labels==c)
        groups.append(rng.choice(ix,(10000,len(ix))))
    return np.hstack(groups)


def gradients():
    result = []
    for c,k in JOBS:
        folder = FIT/c/f"short-joint-{k}"
        rows = [r for e in range(1,7) for r in o.load(folder/f"trace-{e}.csv")]
        assert len(rows)==588
        for group in ("all", "original", "added"):
            extra = {r["id"] for r in o.load(Path("results/s15-v1/data/selection.csv"))}
            sub = [r for r in rows if group=="all" or (r["id"] in extra)==(group=="added")]
            norms = np.array([float(r["norm"]) for r in sub])
            assert np.isfinite(norms).all()
            result.append(dict(cell=c,seed=k,group=group,targets=len(sub),active=sum(norms>0),
                               failed=sum(int(r["failed"]) for r in sub),
                               active_ids=len({r["id"] for r in sub if float(r["norm"])>0}),
                               clamped=sum(int(r["clamped"]) for r in sub),
                               area_active=sum(float(r["area"])!=0 for r in sub),
                               median=np.median(norms),p90=np.quantile(norms,.9),maximum=max(norms),
                               exit_ids=" ".join(sorted({r["id"] for r in sub if int(r["failed"])}))))
    return result


def decision(points,upper):
    checks = {"negative_upper":bool(upper<0)}
    for h in (3,7,30):
        for b in ("MM","s13"):
            for key in ("median","mean","p90","failed"):
                checks[f"{h}_{b}_{key}"] = bool(points[h,"LM"][key]<=points[h,b][key])
    return dict(advance=all(checks.values()),**checks)


def main():
    OUT.mkdir(exist_ok=True)
    support = Path("results/s14-v1/support")
    paths = [p/(s+".json") for p in (FIT,DEST) for s in ("inputs","complete")]
    paths += [support/"complete.json",DEST/"locked.json",Path("results/s15-v1/data/locked.json")]
    paths += [FIT/c/f"short-joint-{k}/checked.json" for c,k in JOBS]
    for p in paths:
        o.g.verify(p)
    o.receipt(OUT/"inputs.json",paths+[Path(__file__)])
    peri = {r["id"]:float(r["peri_km"]) for r in o.load(support/"objects.csv")}
    scores = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):r for r in scores}
    methods = sorted({r["method"] for r in scores})
    assert len(by)==len(scores)==6804 and len(methods)==18
    summary,table,changes,points = [],[],[],{}
    for h in (1,3,7,30):
        panel = [r for r in scores if r["method"]=="coupled" and int(r["horizon"])==h]
        labels = np.array([r["cloud"] for r in panel])
        idx = bootstrap(labels)
        groups = dict(all=np.ones(len(panel),bool),below445=np.array([peri[r["id"]]<445 for r in panel]),
                      accepted=np.array([r["status"]=="ok" for r in panel]))
        groups["rejected"] = ~groups["accepted"]
        groups.update({c:labels==c for c in sorted(set(labels))})
        values = {}
        for m in methods:
            rows = [by[r["id"],h,m] for r in panel]
            fail = np.array([int(r["failed"]) for r in rows],bool)
            x = values[m] = np.array([float(r["km"]) for r in rows])
            assert np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
            for name,mask in groups.items():
                if not mask.any():
                    continue
                v = x[mask]
                out = dict(horizon=h,group=name,method=m,n=len(v),median=np.median(v),mean=np.mean(v),
                           p90=np.quantile(v,.9),maximum=max(v),failed=sum(fail[mask]),
                           extreme=sum((v>10000)&~fail[mask]))
                summary.append(out)
                if name=="all":
                    points[h,m] = out
        for c in CELLS:
            np.testing.assert_array_equal(values[c],np.where(groups["accepted"],values[c+"-free"],values["coupled"]))
        for i,r in enumerate(panel):
            changes.append(dict(horizon=h,id=r["id"],cloud=r["cloud"],status=r["status"],
                                peri=peri[r["id"]],**{m:values[m][i] for m in (*CELLS,"s13","coupled")},
                                delta=values["LM"][i]-values["MM"][i]))
        point = effects({m:np.median(values[m]) for m in CELLS})
        samples = effects({m:np.median(values[m][idx],axis=1) for m in CELLS})
        for m,delta in point.items():
            tail = .0125 if m in ("population","normalization") else .025
            lo,hi = np.quantile(samples[m],[tail,1-tail])
            table.append(dict(horizon=h,contrast=m,delta=delta,level=1-2*tail,lower=lo,upper=hi))
    upper = next(r["upper"] for r in table if r["horizon"]==3 and r["contrast"]=="LM_MM")
    result = decision(points,upper)
    o.atomic(OUT/"decision.json",result)
    for name,rows in (("effects",table),("summary",summary),("gradients",gradients()),("changes",changes)):
        o.save_csv(OUT/(name+".csv"),rows)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S16b factorial comparisons and training traces verified. Advance {result['advance']}.")


if __name__=="__main__":
    main()

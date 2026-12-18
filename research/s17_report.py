"""S17 gradient concentration and paired forecast diagnostics."""
from pathlib import Path
import numpy as np
from research.s17_score import DEST,ROOT,FIT,CELLS,JOBS,o

OUT = ROOT/"report"


def bootstrap(labels):
    rng = np.random.default_rng(1717)
    parts = []
    for c in sorted(set(labels)):
        ix = np.flatnonzero(labels==c)
        parts.append(rng.choice(ix,(10000,len(ix))))
    return np.hstack(parts)


def influence():
    batches,stats = [],[]
    for cell,k in JOBS:
        folder = FIT/cell/f"short-joint-{k}"
        rows = []
        for e in range(1,7):
            o.g.verify(folder/f"epoch-{e}.json")
            traces = o.load(folder/f"trace-{e}.csv")
            assert len({r["id"] for r in traces})==len(traces)==57
            rows.extend(traces)
            for j in range(4):
                group = [r for r in traces if int(r["batch"])==j]
                n = np.array([float(r["norm"]) for r in group])
                w = np.array([float(r["weight"]) for r in group])
                np.testing.assert_allclose(w,1/np.maximum(n,1) if cell.endswith("C") else np.ones_like(n))
                applied = n*w
                batches.append(dict(cell=cell,seed=k,epoch=e,batch=j,n=len(group),
                                    top=group[np.argmax(n)]["id"],raw_share=n.max()/n.sum(),
                                    used_share=applied.max()/applied.sum(),cosine=group[0]["cosine"],
                                    batch_norm=group[0]["batch_norm"]))
        for label in ("all","high","ordinary"):
            group = [r for r in rows if label=="all" or int(r["high"])==int(label=="high")]
            if group:
                stats.append(dict(cell=cell,seed=k,group=label,fragments=len({r["id"] for r in group}),
                                  visits=len(group),failed_targets=sum(int(r["failed"]) for r in group),
                                  area_clamps=sum(int(r["clamped"]) for r in group),
                                  clipped=sum(float(r["weight"])<1 for r in group),
                                  median_norm=np.median([float(r["norm"]) for r in group]),
                                  maximum_norm=max(float(r["norm"]) for r in group)))
    return batches,stats


def decision(points,upper):
    checks = {"negative_upper":bool(upper<0)}
    for h in (3,7,30):
        for b in ("LL","s13"):
            for key in ("median","mean","p90","failed"):
                if h==3 and key=="median":
                    continue
                checks[f"{h}_{b}_{key}"] = bool(points[h,"LC"][key]<=points[h,b][key])
    return dict(advance=all(checks.values()),**checks)


def main():
    OUT.mkdir(exist_ok=True)
    support = Path("results/s14-v1/support")
    paths = [p/(s+".json") for p in (FIT,DEST) for s in ("inputs","complete")]
    paths += [support/"complete.json",DEST/"locked.json",Path("results/s15-v1/data/locked.json")]
    paths += [FIT/c/f"short-joint-{k}/complete.json" for c,k in JOBS]
    for p in paths:
        o.g.verify(p)
    o.receipt(OUT/"inputs.json",paths+[Path(__file__)])
    features = {r["id"]:r for r in o.load(support/"objects.csv")}
    scores = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):r for r in scores}
    methods = sorted({r["method"] for r in scores})
    assert len(by)==len(scores)==6804 and len(methods)==18
    summary,table,changes,points = [],[],[],{}
    for h in (1,3,7,30):
        panel = [r for r in scores if r["method"]=="coupled" and int(r["horizon"])==h]
        labels = np.array([r["cloud"] for r in panel])
        idx = bootstrap(labels)
        groups = dict(all=np.ones(len(panel),bool),
                      below445=np.array([float(features[r["id"]]["peri_km"])<445 for r in panel]),
                      high=np.array([float(features[r["id"]]["prior_loss_m"])>370 for r in panel]),
                      accepted=np.array([r["status"]=="ok" for r in panel]))
        groups["ordinary"] = ~groups["high"]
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
                                high=int(groups["high"][i]),**{m:values[m][i] for m in (*CELLS,"s13","coupled")},
                                delta=values["LC"][i]-values["LL"][i]))
        for m,b in (("LC","LL"),("MC","MM"),("LC","s13"),("LC-free","LL-free"),("MC-free","MM-free")):
            x,y = values[m],values[b]
            lo,hi = np.quantile(np.median(x[idx],axis=1)-np.median(y[idx],axis=1),[.025,.975])
            table.append(dict(horizon=h,method=m,ref=b,delta=np.median(x)-np.median(y),
                              lower=lo,upper=hi,wins=sum(x<y),ties=sum(x==y),losses=sum(x>y),
                              worst_id=panel[np.argmax(x-y)]["id"],worst_change=max(x-y)))
    upper = next(r["upper"] for r in table if r["horizon"]==3 and r["method"]=="LC" and r["ref"]=="LL")
    result = decision(points,upper)
    batches,stats = influence()
    o.atomic(OUT/"decision.json",result)
    for name,rows in (("paired",table),("summary",summary),("batches",batches),("influence",stats),("changes",changes)):
        o.save_csv(OUT/(name+".csv"),rows)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S17b influence and forecast checks completed. Advance {result['advance']}.")


if __name__=="__main__":
    main()

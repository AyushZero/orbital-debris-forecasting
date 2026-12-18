"""Separate object resampling from paired seed sensitivity."""
from pathlib import Path
import numpy as np
from research.s18_train import ROOT, FIT, CELLS, SEEDS, JOBS, o, seal, base
from research.s18_score import DEST, METHODS

OUT = ROOT/"report"
PAIRS = [(p+a,p+b) for p in "ML" for a,b in ("CB","CS","SB")] + [
    (c,"s13") for c in CELLS]


def bootstrap(labels):
    rng = np.random.default_rng(1818)
    groups = [np.flatnonzero(labels==c) for c in sorted(set(labels))]
    return np.hstack([rng.choice(ix,(10000,len(ix))) for ix in groups])


def decision(points,upper,wins):
    result = dict(negative_upper=bool(upper<0), seed_consistency=bool(wins>=5))
    for h in (3,7,30):
        for b in ("MB","s13"):
            for key in ("median","mean","p90","failed"):
                result[f"{h}_{b}_{key}"] = bool(points[h,"MC"][key]<=points[h,b][key])
    return dict(advance=all(result.values()),**result)


def training():
    batches = []
    orders = {}
    first = {}
    for pop in "ML":
        data = base.fold(pop+"B")[0]
        assert all(not r["targets"] for r in data if r["split"]=="collision")
        info = base.old.chronology(data)["short"]
        assert (info["fit"],info["labels"])==(57,98)
        ids = [i for i,r in enumerate(data) if base.old.selected(r)]
        for k in SEEDS:
            for e in range(1,7):
                orders[pop,k,e] = [data[i]["id"] for i in base.old.order(ids,k,e)]
    for cell,k in JOBS:
        folder = FIT/cell/f"short-joint-{k}"
        o.g.verify(folder/"complete.json")
        for e in range(1,7):
            o.g.verify(folder/f"epoch-{e}.json")
            rows = o.load(folder/f"trace-{e}.csv")
            assert len(rows)==len({r["id"] for r in rows})==57
            ids = [r["id"] for r in rows]
            assert orders[cell[0],k,e]==ids
            for j in range(4):
                group = [r for r in rows if int(r["batch"])==j]
                n = np.array([float(r["norm"]) for r in group])
                w = np.array([float(r["weight"]) for r in group])
                expected = {"B":1., "C":1/np.maximum(n,1.), "S":w[0]}[cell[1]]
                np.testing.assert_allclose(w,expected)
                norm = float(group[0]["batch_norm"])
                if e==1 and j==0:
                    key = cell[0],k
                    np.testing.assert_allclose(n,first.setdefault(key,n))
                    if cell.endswith(("C","S")):
                        np.testing.assert_allclose(norm,first.setdefault(key+("norm",),norm))
                batches.append(dict(cell=cell,seed=k,epoch=e,batch=j,norm=norm,
                    cosine=group[0]["cosine"],failed=sum(int(r["failed"]) for r in group),
                    clamped=sum(int(r["clamped"]) for r in group),mean_weight=w.mean()))
    return batches


def main():
    OUT.mkdir(exist_ok=True)
    paths = [d/(k+".json") for d in (FIT,DEST) for k in ("inputs","complete")]
    paths.append(DEST/"locked.json")
    for p in paths:
        o.g.verify(p)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    batches = training()
    rows = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):r for r in rows}
    assert len(by)==len(rows)==378*44
    points,summary,paired,seeds,changes = {},[],[],[],[]
    for h,count in ((1,84),(3,98),(7,91),(30,105)):
        panel = [r for r in rows if r["method"]=="coupled" and int(r["horizon"])==h]
        assert len(panel)==count
        labels = np.array([r["cloud"] for r in panel])
        fallback = np.array([r["status"]!="ok" for r in panel])
        idx = bootstrap(labels)
        values = {}
        for m in ("coupled","s13",*METHODS):
            group = [by[r["id"],h,m] for r in panel]
            assert all((a["cloud"],a["days"],a["status"])==(b["cloud"],b["days"],b["status"])
                       for a,b in zip(group,panel))
            fail = np.array([int(r["failed"]) for r in group],bool)
            x = values[m] = np.array([float(r["km"]) for r in group])
            assert np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
            np.testing.assert_array_equal(x[fallback],values["coupled"][fallback])
            for label in ("all",*sorted(set(labels))):
                mask = labels==label if label!="all" else np.ones(count,bool)
                v = x[mask]
                rec = dict(horizon=h,group=label,method=m,n=len(v),median=np.median(v),
                           mean=v.mean(),p90=np.quantile(v,.9),maximum=v.max(),
                           failed=fail[mask].sum(),extreme=((v>10000)&~fail[mask]).sum())
                summary.append(rec)
                if label=="all":
                    points[h,m] = rec
        for i,r in enumerate(panel):
            changes.append(dict(id=r["id"],cloud=r["cloud"],status=r["status"],horizon=h,
                **{m:values[m][i] for m in ("coupled","s13",*CELLS)},
                delta=values["MC"][i]-values["MB"][i]))
        for a,b in PAIRS:
            x,y = values[a],values[b]
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
            diff = []
            for k in SEEDS:
                u = points[h,f"{a}-{k}"]["median"]
                v = points[h,b if b=="s13" else f"{b}-{k}"]["median"]
                diff.append(u-v)
                seeds.append(dict(horizon=h,method=a,ref=b,seed=k,x=u,y=v,delta=u-v))
            rec = dict(horizon=h,method=a,ref=b,delta=np.median(x)-np.median(y),
                       lower=lo,upper=hi,wins=sum(x<y),ties=sum(x==y),losses=sum(x>y),
                       seed_wins=sum(d<0 for d in diff),seed_mean=np.mean(diff),
                       seed_sd=np.std(diff,ddof=1),seed_min=min(diff),seed_max=max(diff))
            paired.append(rec)
            if (h,a,b)==(30,"MC","MB"):
                result = decision(points,hi,rec["seed_wins"])
    o.atomic(OUT/"decision.json",result)
    for name,data in (("summary",summary),("paired",paired),("seeds",seeds),
                      ("changes",changes),("batches",batches)):
        o.save_csv(OUT/(name+".csv"),data)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S18b replication assessed. Advance {result['advance']}.")


if __name__=="__main__":
    main()

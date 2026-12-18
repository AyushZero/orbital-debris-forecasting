"""Verify S11 decisions and contrasts on the frozen development sample."""
from pathlib import Path
import numpy as np
from research.s11_origin import ROOT, METHODS, gate, o

OLD = Path("results/s10-v1")


def paired(x, clouds):
    rng = np.random.default_rng(1111)
    indices = []
    for cloud in sorted(set(clouds)):
        ids = np.flatnonzero(clouds == cloud)
        indices.append(rng.choice(ids,(10000,len(ids))))
    med = np.median(x[np.hstack(indices)],axis=1)
    ci = np.quantile(med-med[:,[0]],[.025,.975],axis=0)
    result = []
    for i,m in enumerate(METHODS):
        d = x[:,i]-x[:,0]
        result.append(dict(method=m,delta=np.median(x[:,i])-np.median(x[:,0]),
                           lower=ci[0,i],upper=ci[1,i],wins=int(sum(d<0)),ties=int(sum(d==0)),
                           losses=int(sum(d>0)),worst_change=max(d),best_change=min(d)))
    return result


def main():
    dest = ROOT/"report-v2"
    dest.mkdir(exist_ok=True)
    paths = [p/(name+".json") for p in (OLD/"dev",OLD/"audit",ROOT/"synthetic",ROOT/"dev")
             for name in ("inputs","complete")]
    for p in paths:
        o.g.verify(p)
    o.receipt(dest/"inputs.json",paths+[Path(__file__)])
    old = {r["id"]:r for r in o.load(OLD/"dev/individual.csv") if r["method"]=="coupled"}
    counts = {r["id"]:r["active"] for r in o.load(OLD/"audit/bounds.csv")}
    assert set(old) <= set(o.read(OLD/"audit/blocked.json"))
    summary, changes = [], []
    for panel in ("synthetic","dev"):
        audit = o.load(ROOT/panel/"audit.csv")
        data = o.load(ROOT/panel/"individual.csv")
        scores = {(r["id"],r["method"]):r for r in data}
        assert len(scores)==len(data)==len(audit)*len(METHODS)
        groups = {"all":list(range(len(audit)))}
        values, failures = [], []
        for i,r in enumerate(audit):
            k = r["id"]
            starts = o.read(ROOT/panel/(k+".json"))["starts"]
            triggered = r["reason"]=="splice"
            assert starts["guard"]==starts["splice" if triggered else "coupled"]
            assert starts["switch"]==starts["prior" if triggered else "coupled"]
            row = [scores[k,m] for m in METHODS]
            assert len({s["days"] for s in row})==1
            for s in row:
                if int(s["failed"]):
                    assert float(s["km"])==o.g.FAIL_KM
                else:
                    v = [float(s[a]) for a in ("radial","along","normal")]
                    np.testing.assert_allclose(np.linalg.norm(v),float(s["km"]))
            v = [float(s["km"]) for s in row]
            values.append(v)
            failures.append([int(s["failed"]) for s in row])
            tags = ["triggered" if triggered else "unchanged"]
            if panel=="dev":
                for name in ("km","days","failed"):
                    np.testing.assert_allclose(float(row[0][name]),float(old[k][name]),rtol=1e-9,atol=1e-6)
                tags += [r["cloud"], "full_"+r["full"], "bounds_"+counts[k]]
            else:
                tags += [r["case"].split("_")[0],r["cadence"]]
            for tag in tags:
                groups.setdefault(tag,[]).append(i)
            changes.append(dict(panel=panel,id=k,reason=r["reason"],full=r["full"],prior_status=r["prior"],
                                n=r["n"],gap=r["gap"],delta_p=r["delta_p"],arc_m=r["arc_m"],
                                scale_m=r["scale_m"],**dict(zip(METHODS,v)),delta=v[3]-v[0]))
        x, f = np.array(values), np.array(failures)
        for group, indices in groups.items():
            for j,m in enumerate(METHODS):
                q = x[indices,j]
                summary.append(dict(panel=panel,group=group,method=m,n=len(q),
                                    median=np.median(q),p90=np.quantile(q,.9),maximum=max(q),
                                    mean=np.mean(q),failed=sum(f[indices,j]),
                                    extreme=sum((q>10000)&(f[indices,j]==0))))
        if panel=="synthetic":
            clean = x[groups["clean"]]
            clean_max = float(max(clean[:,3]-clean[:,0]))
        else:
            assert len(audit)==len(old)==146
            comparison = paired(x,np.array([r["cloud"] for r in audit]))
            rule = dict(upper_below_zero=bool(comparison[3]["upper"]<0),
                        p90_ok=bool(np.quantile(x[:,3],.9)<=np.quantile(x[:,0],.9)),
                        maximum_ok=bool(max(x[:,3])<=max(x[:,0])),
                        failures_ok=bool(sum(f[:,3])<=sum(f[:,0])),
                        clean_ok=clean_max<=.1)
    o.atomic(dest/"decision.json", dict(advance=all(rule.values()),clean_max_delta=clean_max,**rule))
    for name, table in (("summary",summary),("changes",changes),("paired",comparison)):
        o.save_csv(dest/(name+".csv"),table)
    o.receipt(dest/"complete.json",[dest/"inputs.json",dest/"decision.json",*dest.glob("*.csv")])
    o.log(f"S11 verified prior baseline and decision. Advance {all(rule.values())}.")


if __name__=="__main__":
    main()

"""Single frozen within-event comparison on the reserved S22 IDs."""
from pathlib import Path
import numpy as np
from research.s22_forecast import ROOT,LOCK,OUT,DEST,METHODS,o,seal

REPORT = ROOT/"report"


def decision(points,upper):
    checks = dict(negative_upper=bool(upper<0))
    for h in (7,30):
        for key in ("mean","p90","failed"):
            checks[f"{h}_{key}"] = bool(points[h,"selected"][key]<=points[h,"coupled"][key])
    return dict(supported=all(checks.values()),**checks)


def compare(x,y):
    idx = np.random.default_rng(2222).integers(len(x),size=(10000,len(x)))
    lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
    return dict(delta=np.median(x)-np.median(y),lower=lo,upper=hi,
                wins=sum(x<y),ties=sum(x==y),losses=sum(x>y))


def main():
    REPORT.mkdir(exist_ok=True)
    paths = [OUT/"inputs.json",OUT/"timestamps.json",OUT/"complete.json",LOCK/"complete.json",
             DEST/"complete.json",*sorted(OUT.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(REPORT/"inputs.json",paths+[Path(__file__)])
    panel = o.read(LOCK/"ids.json")
    times = o.read(OUT/"epochs.json")
    rows,coverage = [],[]
    for r in panel:
        k = r["id"]
        x = np.load(DEST/"tracks"/(k+".npy"))
        i = int(r["n"])-1
        assert x[i,0]==r["origin"]
        forecast = o.read(OUT/(k+".json"))
        for h in (7,30):
            j = o.label(x,i,h)
            group = [s for s in forecast if s["horizon"]==h]
            assert (j is None)==(times[k][str(h)] is None)
            coverage.append(dict(**r,horizon=h,matched=int(j is not None)))
            if j is None:
                assert not group
                continue
            assert [s["method"] for s in group]==list(METHODS)
            for s in group:
                assert s["id"]==k and s["epoch"]==x[j,0]
                pred = s.pop("position")
                fail = pred is None
                v = [None]*3 if fail else o.rtn(np.array(pred),x[j,1:7])
                rows.append(dict(**s,peri=r["peri"],failed=int(fail),
                        km=o.g.FAIL_KM if fail else np.linalg.norm(v),radial=v[0],along=v[1],normal=v[2]))
    by = {(r["id"],r["horizon"],r["method"]):r for r in rows}
    assert len(by)==len(rows)
    points,summary,paired,changes = {},[],[],[]
    for h in (7,30):
        ids = [r["id"] for r in coverage if r["matched"] and r["horizon"]==h]
        accepted = np.array([by[k,h,"coupled"]["status"]=="ok" for k in ids])
        values = {}
        for m in METHODS:
            rec = [by[k,h,m] for k in ids]
            x = values[m] = np.array([r["km"] for r in rec])
            fail = np.array([r["failed"] for r in rec],bool)
            assert np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
            np.testing.assert_array_equal(x[~accepted],values["coupled"][~accepted])
            for group,mask in (("all",np.ones(len(ids),bool)),("accepted",accepted),("fallback",~accepted)):
                v = x[mask]
                if not len(v):
                    continue
                s = dict(horizon=h,method=m,group=group,n=len(v),median=np.median(v),
                         mean=v.mean(),p90=np.quantile(v,.9),maximum=v.max(),
                         failed=fail[mask].sum(),extreme=((v>10000)&~fail[mask]).sum())
                if group=="all":
                    points[h,m] = s
                summary.append(s)
        for m,b in (("selected","coupled"),("selected","s13"),("wide","coupled"),("s13","coupled")):
            d = compare(values[m],values[b])
            paired.append(dict(horizon=h,method=m,ref=b,**d))
            if h==30 and (m,b)==("selected","coupled"):
                upper = d["upper"]
        for i,k in enumerate(ids):
            r = by[k,h,"selected"]
            assert r["km"]==values[r["choice"]][i]
            changes.append(dict(id=k,horizon=h,days=r["days"],peri=r["peri"],status=r["status"],
                                choice=r["choice"],delta=r["km"]-values["coupled"][i],
                                **{m:values[m][i] for m in METHODS}))
    result = decision(points,upper)
    o.atomic(REPORT/"decision.json",result)
    for name,data in (("individual",rows),("coverage",coverage),("summary",summary),
                      ("paired",paired),("changes",changes)):
        o.save_csv(REPORT/(name+".csv"),data)
    seal(REPORT/"complete.json",[REPORT/"inputs.json",REPORT/"decision.json",*REPORT.glob("*.csv")])
    o.log(f"S22 scored locked replication. Improvement supported {result['supported']}. Close propagation study.")


if __name__=="__main__":
    main()

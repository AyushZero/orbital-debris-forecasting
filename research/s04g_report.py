"""Verify receipts, paired outcomes and geometry of extreme errors."""
from pathlib import Path
import numpy as np
from debris.model import MU,R
from research.s04_report import metric, compare
from research.s04g_state import ROOT, g, load, save_csv, receipt, data
from research.s04g_score import METHODS, TRANSFER, track, prefix
from research.s04g_freeze import selection


def geometry(r):
    x = track(r["cloud"],r["id"])
    y = x[prefix(x)[0],1:7]
    p,v = y[:3],y[3:]
    dist = np.linalg.norm(p)
    a = 1/(2/dist-v@v/MU)
    ecc = np.linalg.norm(np.cross(v,np.cross(p,v))/MU-p/dist)
    return dict(perigee=(a*(1-ecc)-R)/1000,apogee=(a*(1+ecc)-R)/1000,ecc=ecc)


def summarize(group,x,method,cloud):
    valid = [r for r in group if not int(r["failed"])]
    med,p90 = metric(x)
    return dict(method=method,cloud=cloud,n=len(group),median=med,p90=p90,mean=x.mean(),
                failed=len(group)-len(valid),extreme=sum(float(r["km"])>10000 for r in valid),
                clipped=sum(r.get("clipped")=="1" for r in group),
                fallback=sum(r["status"] not in ("ok","raw") for r in group),
                **{k:np.median([abs(float(r[k])) for r in valid]) if valid else ""
                   for k in ("radial","along","normal")})


def main():
    files = [ROOT/(s+".json") for s in ("inputs","frozen","audit/inputs","audit/complete",
                                        "score-inputs","early/complete","transfer/complete")]
    for path in files:
        g.verify(path)
    choices = load(ROOT/"choices.csv")
    assert [r["id"] for r in choices]==[r["id"] for r in selection()[0]]
    summary,contrasts,cases = [],[],[]
    for panel,clouds,n in (("early",data.EARLY,32),("transfer",(TRANSFER,),48)):
        table = load(ROOT/panel/"individual.csv")
        by = {(r["id"],r["method"]):r for r in table}
        assert len(table)==len(by)==n*len(clouds)*len(METHODS)
        errors = {}
        for method in METHODS:
            groups = [[by[r["id"],method] for r in choices if r["cloud"]==c] for c in clouds]
            x = np.array([[float(r["km"]) for r in group] for group in groups])
            assert x.shape==(len(clouds),n) and np.isfinite(x).all()
            errors[method] = x
            for i,c in enumerate(clouds):
                summary.append(summarize(groups[i],x[i:i+1],method,c))
            if panel=="early":
                summary.append(summarize(sum(groups,[]),x,method,"macro"))
        for r in choices:
            if r["cloud"] not in clouds:
                continue
            scores = [by[r["id"],m] for m in METHODS]
            assert len({s["days"] for s in scores})==1
            for s in scores:
                if int(s["failed"]):
                    assert float(s["km"])==g.FAIL_KM
                else:
                    np.testing.assert_allclose(float(s["km"]),np.linalg.norm(
                        [float(s[k]) for k in ("radial","along","normal")]))
            cases.append(dict(**r,**geometry(r),**{s["method"]+"_km":s["km"] for s in scores},
                              failures=sum(int(s["failed"]) for s in scores),
                              extreme=sum(float(s["km"])>10000 and not int(s["failed"]) for s in scores)))
        draw = np.random.default_rng(407).integers(0,n,(10000,len(clouds),n))
        for method,ref in (("control_fit","control"),("fixed_fit","fixed"),("joint_fit","joint"),
                           ("control_full","control"),("control_p","control_fit"),("control","fixed"),
                           ("control_fit","fixed_fit"),("control_fit","joint_fit"),("joint","fixed")):
            x,y = errors[method],errors[ref]
            delta,ci = compare(x,y,draw)
            for j,key in enumerate(("median","p90")):
                contrasts.append(dict(panel=panel,method=method,ref=ref,metric=key,delta=delta[j],
                                      lower=ci[0,j],upper=ci[1,j],wins=(x<y).sum(),
                                      ties=(x==y).sum(),losses=(x>y).sum()))
    for name,rows in (("summary",summary),("contrasts",contrasts),("cases",cases)):
        path = ROOT/(name+".csv")
        save_csv(path,rows)
        files.append(path)
    receipt(ROOT/"report.json",files+[Path(__file__),Path("research/s04_report.py")])


if __name__=="__main__":
    main()

"""Paired deterministic stress diagnostics and existing failure review."""
from pathlib import Path
import numpy as np
from research.s21_score import ROOT, FIT, DEST, METHODS, base, o, seal

OUT = ROOT/"report"
GROUPS = ("persistent","reverted","solar","irregular","sparse","noise","combined")
S19 = Path("results/s19-v1/report")


def decision(points,m):
    checks = {}
    for h in (7,30):
        for group in (("stress",) if h==7 else ("stress",*GROUPS)):
            a,b = (points[h,group,k] for k in (m,"coupled"))
            keys = ("median","mean","p90","exits") if group=="stress" else ("p90","exits")
            for key in keys:
                good = a[key]<b[key] if key=="median" else a[key]<=b[key]
                checks[f"{h}_{group}_{key}"] = bool(good)
    return dict(advance=all(checks.values()),**checks)


def cases():
    old = o.load(S19/"objects.csv")
    focus = {r["id"] for r in old if int(r["failed"]) or float(r["s13_km"])>10000}
    assert len(focus)==5
    focus.add("34105")
    assert focus<=set(o.read(base.EXTRA/"blocked.json"))
    by = {(r["panel"],r["id"],r["method"]):r for panel in ("full","collision")
          for r in o.load(base.ROOT/panel/"score/individual.csv")}
    results = []
    for k in sorted(focus):
        c = by["full",k,"selected"]
        prev = next(r for r in old if r["id"]==k)
        assert float(c["days"])==float(prev["days"])
        coupled,wide = [by["collision",k,m] for m in ("coupled","wide")]
        if c["inner"]=="ok":
            assert (coupled["km"],wide["km"])==(c["inner_coupled"],c["inner_wide"])
        results.append(dict(id=k,status=c["status"],inner=c["inner"],choice=c["choice"],
            tail_days=wide["days"],tail_coupled=coupled["km"],tail_wide=wide["km"],
            prior_drag=wide["drag"],refit_drag=c["drag"],shift=c["shift"],dp=c["dp"],
            coupled=by["full",k,"coupled"]["km"],wide=by["full",k,"wide"]["km"],
            selected=c["km"],s13=prev["s13_km"],failed=c["failed"]))
    return results


def summarize(group,h,m,rows):
    panel = [r for r in rows if r["method"]==m]
    valid = [r for r in panel if not int(r["truth_exit"])]
    x = np.array([float(r["km"]) for r in valid])
    fail = np.array([int(r["pred_exit"]) for r in valid],bool)
    assert len(x) and np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
    summary = dict(horizon=h,group=group,method=m,n=len(panel),valid=len(x),
              truth_exits=len(panel)-len(x),exits=fail.sum(),
              predicted_exits_all=sum(int(r["pred_exit"]) for r in panel),
              median=np.median(x),mean=x.mean(),p90=np.quantile(x,.9),maximum=x.max(),
              worst=valid[np.argmax(x)]["block"]+"/"+valid[np.argmax(x)]["case"])
    return summary,{(r["block"],r["case"]):float(r["km"]) for r in valid}


def main():
    OUT.mkdir(exist_ok=True)
    paths = [base.EXTRA/"locked.json",S19/"complete.json"]
    for d in (FIT,DEST,base.ROOT/"full/score",base.ROOT/"collision/score"):
        paths.extend([d/"complete.json",d/"inputs.json",*sorted(d.glob("*.sha.json"))])
    for p in paths:
        o.g.verify(p)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    data = o.load(DEST/"individual.csv")
    by = {(int(r["horizon"]),r["block"],r["case"],r["method"]):r for r in data}
    assert len(by)==len(data)==1008
    for (h,b,c,m),r in by.items():
        if m=="selected":
            assert r["km"]==by[h,b,c,r["choice"]]["km"]
        if c.startswith("persistent"):
            other = by[h,b,c.replace("persistent","reverted"),m]
            assert all(r[k]==other[k] for k in ("history","drag","shift","dp","pred_exit"))
    summary,paired,recovery,points = [],[],[],{}
    for h in (7,30):
        for group in ("clean","stress",*GROUPS,"350","550","800"):
            def include(r):
                if group=="stress":
                    return r["group"]!="clean"
                if group.isdigit():
                    return r["peri"]==group and r["group"]!="clean"
                return r["group"]==group
            rows = [r for r in data if int(r["horizon"])==h and include(r)]
            for m in METHODS:
                out,x = summarize(group,h,m,rows)
                summary.append(out)
                points[h,group,m] = out
                if h==7:
                    subset = [r for r in rows if r["method"]==m]
                    recovery.append(dict(group=group,method=m,n=len(subset),
                        rejected=sum(r["status"]!="ok" for r in subset),
                        angle=sum(r["status"]=="angle" for r in subset),
                        sparse=sum(r["status"]=="sparse" for r in subset),
                        inner_valid=sum(r["inner"]=="ok" for r in subset),
                        chose_wide=sum(r["choice"]=="wide" for r in subset),
                        physical_mae=np.mean([float(r["physical_error"]) for r in subset]),
                        effective_mae=np.mean([float(r["effective_error"]) for r in subset])))
                if m=="coupled":
                    ref = x
                else:
                    assert x.keys()==ref.keys()
                    delta = np.array([x[k]-ref[k] for k in x])
                    paired.append(dict(horizon=h,group=group,method=m,
                        median_change=out["median"]-points[h,group,"coupled"]["median"],
                        wins=sum(delta<0),ties=sum(delta==0),losses=sum(delta>0),
                        worst_change=delta.max(),worst="/".join(list(x)[np.argmax(delta)])))
    result = {m:decision(points,m) for m in ("wide","selected")}
    o.atomic(OUT/"decision.json",result)
    for name,rows in (("summary",summary),("recovery",recovery),("paired",paired),("cases",cases())):
        o.save_csv(OUT/(name+".csv"),rows)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S21b stress criteria. Wide {result['wide']['advance']}, selected {result['selected']['advance']}.")


if __name__=="__main__":
    main()

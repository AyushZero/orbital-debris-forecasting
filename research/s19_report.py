"""Paired day-30 ablations, time-window checks and conditional phase diagnostics."""
from pathlib import Path
import numpy as np
from research.s19_replay import ROOT,OUT,SCORES,SUPPORT,TOL,o,seal

REPORT = ROOT/"report"
METHODS = ("s13","raw","state","area","half","coupled","MC")


def bootstrap(labels):
    rng = np.random.default_rng(1919)
    groups = [np.flatnonzero(labels==c) for c in sorted(set(labels))]
    return np.hstack([rng.choice(ix,(10000,len(ix))) for ix in groups])


def flags(prefix):
    return dict(rejected=prefix["status"]!="ok",low=float(prefix["peri_km"])<445,
                exposure=float(prefix["prior_loss_m"])>370)


def phase(trace):
    days = np.array([float(r["days"]) for r in trace])
    angle = np.array([float(r["unwrapped"]) for r in trace])
    assert days[0]==0 and np.all(np.diff(days)>0)
    turns = np.rint((angle-[float(r["angle"]) for r in trace])/360).astype(int)
    return dict(samples=len(trace),last_day=days[-1],max_gap=np.diff(days).max(initial=0.),
                max_jump=np.abs(np.diff(angle)).max(initial=0.),crossings=np.abs(np.diff(turns)).sum(),
                last_turns=turns[-1],last_unwrapped=angle[-1])


def main():
    REPORT.mkdir(exist_ok=True)
    paths = [OUT/"inputs.json",OUT/"complete.json",SCORES/"complete.json",SUPPORT/"complete.json",
             *sorted(OUT.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(REPORT/"inputs.json",paths+[Path(__file__)])
    prefix = {r["id"]:r for r in o.load(SUPPORT/"objects.csv") if r["split"]=="collision"}
    ids = sorted(prefix)
    assert len(ids)==105
    traces = {k:[] for k in ids}
    for r in o.load(OUT/"trace.csv"):
        traces[r["id"]].append(r)
    rows = o.load(OUT/"scores.csv")
    rows.extend(r for r in o.load(SCORES/"individual.csv")
                if r["method"] in ("coupled","MC") and r["horizon"]=="30")
    score = {(r["id"],r["method"]):r for r in rows if r["horizon"]=="30"}
    assert len(score)==len(ids)*len(METHODS)
    timing = []
    for h,tol in TOL.items():
        panel = [r for r in rows if r["method"]=="s13" and int(r["horizon"])==h]
        d = np.array([float(r["days"]) for r in panel])
        assert np.all(abs(d-h)<=tol)
        ok = [r for r in panel if not int(r["failed"])]
        timing.append(dict(horizon=h,n=len(d),missing=105-len(d),earliest=min(d),latest=max(d),
                      median_offset_hours=np.median(abs(d-h))*24,
                      median_abs_along=np.median([abs(float(r["along"])) for r in ok]),
                      median_abs_angle=np.median([abs(float(r["angle"])) for r in ok])))
    objects = []
    for k in ids:
        r = score[k,"s13"]
        f = prefix[k]
        assert r["status"]==f["status"] and r["cloud"]==f["cloud"]
        g = phase(traces[k])
        half = score[k,"half"]
        change = None
        if not int(r["failed"]):
            assert g["last_day"]==float(r["days"])
            if not int(half["failed"]):
                change = np.linalg.norm([float(half[a])-float(r[a]) for a in ("radial","along","normal")])
        else:
            assert float(r["km"])==o.g.FAIL_KM
        objects.append(dict(**{a:r[a] for a in ("id","cloud","status","days","angle","radial","along",
                           "normal","radius_diff","area","dp","shift","failed","exit_days","last_km")},
                       **g,step_shift_km=change,half_exit=half["exit_days"],
                       peri_km=f["peri_km"],prior_loss_m=f["prior_loss_m"],
                       **{m+"_km":score[k,m]["km"] for m in METHODS}))
    accepted = np.array([prefix[k]["status"]=="ok" for k in ids])
    clouds = np.array([prefix[k]["cloud"] for k in ids])
    values = {m:np.array([float(score[k,m]["km"]) for k in ids]) for m in METHODS}
    failed = {m:np.array([int(score[k,m]["failed"]) for k in ids],bool) for m in METHODS}
    for m in METHODS:
        assert np.isfinite(values[m]).all() and np.all(values[m][failed[m]]==o.g.FAIL_KM)
        if m!="half":
            np.testing.assert_array_equal(values[m][~accepted],values["raw"][~accepted])
    summary,paired,risks = [],[],[]
    groups = dict(all=np.ones(len(ids),bool),accepted=accepted,fallback=~accepted)
    groups.update({c:accepted & (clouds==c) for c in sorted(set(clouds))})
    for name,mask in groups.items():
        idx = bootstrap(clouds[mask])
        for m in METHODS:
            x = values[m][mask]
            fail = failed[m][mask]
            summary.append(dict(group=name,method=m,n=len(x),median=np.median(x),mean=x.mean(),
                           p90=np.quantile(x,.9),failed=fail.sum(),extreme=((x>10000)&~fail).sum()))
        for m,b in [("s13","state"),("s13","area")]+[(a,"raw") for a in METHODS if a!="raw"]:
            x,y = values[m][mask],values[b][mask]
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
            paired.append(dict(group=name,method=m,ref=b,delta=np.median(x)-np.median(y),
                          lower=lo,upper=hi,wins=sum(x<y),ties=sum(x==y),losses=sum(x>y)))
    event = failed["s13"] | (values["s13"]>10000)
    for name in flags(prefix[ids[0]]):
        flag = np.array([flags(prefix[k])[name] for k in ids])
        tp = (flag & event).sum()
        risks.append(dict(flag=name,total=flag.sum(),events=event.sum(),tp=tp,
                          fp=flag.sum()-tp,fn=event.sum()-tp,precision=tp/flag.sum() if flag.any() else None,
                          recall=tp/event.sum() if event.any() else None))
    for name,table in (("objects",objects),("summary",summary),("paired",paired),
                       ("flags",risks),("timing",timing)):
        o.save_csv(REPORT/(name+".csv"),table)
    seal(REPORT/"complete.json",[REPORT/"inputs.json",*REPORT.glob("*.csv")])
    o.log("S19b paired contrasts, timing, geometry and prefix diagnostics sealed.")


if __name__=="__main__":
    main()

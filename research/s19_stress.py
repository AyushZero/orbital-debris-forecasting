"""Post hoc force sensitivity for saturated and rejected starts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s19_replay import ROOT,OUT,DATA,track,setup,o,seal,drift,FIXED,integrate,state
from research.s19_report import REPORT
from research.s12_model import step as rk4

DEST = ROOT/"stress"
CASES = dict(control=(1.,1.),drag_half=(.5,1.),drag_double=(2.,1.),solar_double=(1.,2.))


def group(status,base):
    if status!="ok":
        return "fallback"
    if np.allclose(base,[3000.,60.,.2],rtol=0,atol=1e-9):
        return "saturated"


def perturb(env,area,drag,solar):
    # Area enters both accelerations. Compensate drag through log density.
    return (env[0],env[1]+np.log(drag/solar),*env[2:]),area*solar


def boundary(y,area,env,step,day):
    t = round(day*o.DAY/step)*step-step
    last = integrate(y,0.,t,step,area,env,FIXED,False)[0]
    bad = rk4(t,last.astype(np.complex128),step,area,env,FIXED,np.zeros(4)).real
    altitude = lambda v: (np.linalg.norm(state(v)[:3])-o.R)/1000
    assert altitude(last)>120 and altitude(bad)<=120
    return dict(step=step,seconds=t+step,previous_km=altitude(last),exit_km=altitude(bad))


def one(r):
    k = r["id"]
    dest = DEST/(k+".json")
    receipt = DEST/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(dest)
    torch.set_num_threads(1)
    start = np.array(o.read(DATA/(k+".json"))["origin"])
    x = track(r["cloud"],k)
    i = o.prefix(x)[0]
    target = x[o.label(x,i,30),:7]
    dt = target[0]-start[0]
    net,weather = setup()
    env = o.inputs(net,o.context(weather,start,dt,"persistence"))[0]
    y = o.elements(torch.tensor(start[1:])).numpy()
    y[0] += float(r["dp"])
    y[5] += float(r["shift"])/np.linalg.norm(start[1:4])
    rows,limits = [],[]
    for name,(d,s) in CASES.items():
        e,a = perturb(env,float(r["area"]),d,s)
        pred,err = next(drift(y,a,e,60.,[dt]))
        km = o.g.FAIL_KM if err else np.linalg.norm(o.rtn(pred,target[1:]))
        if name=="control":
            np.testing.assert_allclose(km,float(r["s13_km"]),rtol=1e-9,atol=1e-6)
            if err:
                for step,key in ((60.,"exit_days"),(30.,"half_exit")):
                    limits.append(dict(id=k,**boundary(y,a,e,step,float(r[key]))))
        rows.append(dict(id=k,group=r["group"],case=name,km=km,failed=int(bool(err)),
                         delta=km-float(r["s13_km"])))
    result = dict(rows=rows,limits=limits)
    o.atomic(dest,result)
    o.receipt(receipt,[DEST/"inputs.json",dest])
    return result


def main():
    DEST.mkdir(exist_ok=True)
    files = [REPORT/"complete.json",OUT/"complete.json",OUT/"inputs.json",DATA/"complete.json"]
    for p in files:
        o.g.verify(p)
    jobs = []
    for r in o.load(REPORT/"objects.csv"):
        r["group"] = group(r["status"],o.read(DATA/(r["id"]+".json"))["base"])
        if r["group"]:
            jobs.append(r)
    assert len(jobs)==19
    seal(DEST/"inputs.json",files+[Path(__file__),Path("research/s12_model.py")])
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(one,jobs))
    rows = [r for v in results for r in v["rows"]]
    limits = [r for v in results for r in v["limits"]]
    summary = []
    for g in ("saturated","fallback"):
        for c in CASES:
            panel = [r for r in rows if r["group"]==g and r["case"]==c]
            x = [r["km"] for r in panel]
            summary.append(dict(group=g,case=c,n=len(x),median=np.median(x),mean=np.mean(x),
                           p90=np.quantile(x,.9),wins=sum(r["delta"]<0 for r in panel),
                           failed=sum(r["failed"] for r in panel)))
    for name,table in (("individual",rows),("boundary",limits),("summary",summary)):
        o.save_csv(DEST/(name+".csv"),table)
    seal(DEST/"complete.json",[DEST/"inputs.json",*DEST.glob("*.csv"),*DEST.glob("*.sha.json")])
    o.log("S19b2 sealed 19 controls and 57 post hoc force perturbations.")


if __name__=="__main__":
    main()

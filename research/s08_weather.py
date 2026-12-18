"""Post hoc recorded-weather sensitivity only. No parameter or scoring changes."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import numpy as np
from research.s08_import import SOURCE
from research.s08_fit import ROOT,receipt,g,load,read,save_csv,log
from research import s07_orbit as orbit
from debris.prepare import atomic

DEST = ROOT/"weather"
BASE = ROOT/"strict/transfer"
METHODS = ("fixed","shared","individual")


def one(job):
    r,original = job
    k = r["id"]
    path = DEST/(k+".json")
    if path.exists():
        return read(path)
    x = np.load(SOURCE/"tracks"/(k+".npy"))
    i = orbit.prefix(x)[0]
    j = orbit.label(x,i,30)
    assert x[i,0]==r["origin"] and x[j,0]==float(original["fixed"]["epoch"])
    net,weather = orbit.setup()
    ctx = orbit.context
    def observed(drivers,row,dt,mode):
        assert mode=="persistence"
        return ctx(drivers,row,dt,"observed")
    params = {m:r["params"][m] for m in METHODS}
    with patch.object(orbit,"context",observed):
        preds = orbit.predict(x[:i+1],r["area"],params,net,weather,{30:x[j,0]-x[i,0]})
    rows = []
    for m in METHODS:
        p = preds[m,30]
        ref = original[m]
        assert float(ref["area"])==r["area"]*(1+params[m][2])
        rows.append(dict(id=k,method=m,persistence=float(ref["km"]),failed_p=int(ref["failed"]),
                         observed=g.FAIL_KM if p is None else float(np.linalg.norm(p[:3]-x[j,1:4])/1000),
                         failed_o=int(p is None)))
    atomic(path,rows)
    return rows


def main():
    DEST.mkdir(exist_ok=True)
    paths = [BASE/"prefix/inputs.json",BASE/"prefix/complete.json",BASE/"scores/complete.json"]
    for path in paths:
        g.verify(path)
    receipt(DEST/"inputs.json",paths+[Path(__file__)])
    scores = {(s["id"],s["method"]):s for s in load(BASE/"scores/individual.csv") if s["horizon"]=="30"}
    jobs = [(r,{m:scores[r["id"],m] for m in METHODS}) for r in read(BASE/"prefix/decisions.json")
            if (r["id"],"fixed") in scores]
    assert len(jobs)==61
    with ProcessPoolExecutor(3) as pool:
        rows = sum(pool.map(one,jobs),[])
    summary = []
    for m in METHODS:
        part = [r for r in rows if r["method"]==m]
        x,y = np.array([[r["persistence"],r["observed"]] for r in part]).T
        summary.append(dict(method=m,n=len(part),persistence=np.median(x),observed=np.median(y),
                            wins=sum(y<x),ties=sum(y==x),losses=sum(y>x),
                            fail_p=sum(r["failed_p"] for r in part),fail_o=sum(r["failed_o"] for r in part),
                            both=sum(r["failed_o"]*r["failed_p"] for r in part)))
    save_csv(DEST/"summary.csv",summary)
    save_csv(DEST/"individual.csv",rows)
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"summary.csv",DEST/"individual.csv",
                                  *[DEST/(r["id"]+".json") for r,_ in jobs]])
    log("S08e 61 strict MICROSAT-R cases, recorded-weather sensitivity saved separately.")


if __name__=="__main__":
    main()

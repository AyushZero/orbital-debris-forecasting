"""Post hoc crossed driver and initialization diagnostic on failed S09b cases."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from research.s09_arcs import ROOT,orbit,track,load,read,save_csv,g,receipt,atomic,DAY
from research.s09_density import Density,forecast

DEST = ROOT/"exits"


def one(job):
    panel,k,h = job
    path = DEST/(k+"-"+str(h)+".json")
    if path.exists():
        return read(path)
    r = read(ROOT/panel/(k+".json"))
    x = track(r["cloud"],k)
    i = orbit.prefix(x)[0]
    j = orbit.label(x,i,h)
    dt = x[j,0]-x[i,0]
    net,weather = orbit.setup()
    info,params = orbit.estimate(x[:i+1],r["area"],net,weather)
    assert info["status"]==r["full"]
    np.testing.assert_allclose(params["coupled"],r["params"]["full"],atol=1e-7)
    args = orbit.inputs(net,orbit.context(weather,x[i],dt,"persistence"))
    density = Density(x[i,0],weather,args[0],dt)
    rows = []
    for m in ("fixed","full","segmented"):
        state = x[i,1:7]
        a = .02
        if m!="fixed":
            shift,dp,da = r["params"][m]
            a = r["area"]*(1+da)
            if shift or dp:
                state = orbit.adjust(state,shift,dp)
        y = orbit.elements(torch.tensor(state)).numpy()
        for mode,step in [("profile",60.),("local",60.)]+([("local",30.)] if m=="full" else []):
            z,diag = forecast(y,dt,a,args,density,mode,step,step*180)
            km = None
            if diag["status"]=="ok":
                km = np.linalg.norm(orbit.cartesian(torch.tensor(z)).numpy()[:3]-x[j,1:4])/1000
            rows.append(dict(panel=panel,id=k,horizon=h,method=m,area=a,mode=mode,step=step,km=km,**diag))
    atomic(path,rows)
    return rows


def main():
    DEST.mkdir(exist_ok=True)
    sources = [ROOT/"report/complete.json",ROOT/"physics/inputs.json"]
    for p in sources:
        g.verify(p)
    receipt(DEST/"inputs.json",sources+[Path(__file__)])
    table = {(panel,r["id"],int(r["horizon"]),r["method"]):r for panel in ("collision","transfer")
             for r in load(ROOT/panel/"scores/individual.csv")}
    jobs = sorted({key[:3] for key,r in table.items() if int(r["failed"])})
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(one,jobs),[])
    assert len(rows)==7*len(jobs)
    for r in rows:
        if r["method"]!="fixed" and r["mode"]=="profile":
            ref = table[r["panel"],r["id"],r["horizon"],r["method"]]
            assert int(ref["failed"])==int(r["km"] is None)
            if r["km"] is not None:
                np.testing.assert_allclose(r["km"],float(ref["km"]),atol=1e-6)
    save_csv(DEST/"replay.csv",rows)
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"replay.csv",
                                 *[DEST/(k+"-"+str(h)+".json") for _,k,h in jobs]])


if __name__=="__main__":
    main()

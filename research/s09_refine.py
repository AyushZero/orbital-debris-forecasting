"""Isolate predictor block and step effects for local density."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s09_physics import (ROOT,DEST,synthetic,utc,DAY,cartesian,elements,data,prefix,label,
    setup,context,inputs,Density,forecast,load,read,atomic,receipt,save_csv,g)
OUT = ROOT/"refine"


def one(k):
    path = OUT/(k+".json")
    if path.exists():
        return read(path)
    original = read(DEST/(k+".json"))
    cases = [r for r in original["scores"] if r["mode"]=="local"]
    net,weather = setup()
    if k.startswith("sim-"):
        y = synthetic(*map(int,k.split("-")[1:]))
        origin = np.r_[utc("2009-03-15"),cartesian(torch.tensor(y)).numpy()]
        dt,chunk = DAY*30.,10800.
    else:
        x = data.track(cases[0]["cloud"],k)
        i = prefix(x)[0]
        j = label(x,i,30)
        origin = x[i]
        y = elements(torch.tensor(origin[1:7])).numpy()
        dt,chunk = x[j,0]-origin[0],5400.
    args = inputs(net,context(weather,origin,dt,"persistence"))
    density = Density(origin[0],weather,args[0],dt)
    rows = []
    for r in cases:
        if r["step"]!=60:
            continue
        z,d = forecast(y,dt,r["area"],args,density,"local",30.,chunk)
        result = dict(id=k,area=r["area_mode"],coarse=r["status"],fine=d["status"],block=chunk,
                      seconds=(d["days"]-r["days"])*DAY)
        if k.startswith("sim-"):
            short = next(a for a in cases if a["step"]==30 and a["area_mode"]==r["area_mode"])
            result.update(short=short["status"],block_seconds=(d["days"]-short["days"])*DAY)
        if d["status"]=="ok":
            pos = cartesian(torch.tensor(z)).numpy()[:3]
            if "position" in r:
                result["separation_m"] = np.linalg.norm(pos-r["position"])
            if k.startswith("sim-"):
                if "position" in short:
                    result["block_m"] = np.linalg.norm(pos-short["position"])
            else:
                result.update(coarse_km=r["km"],fine_km=np.linalg.norm(pos-x[j,1:4])/1000)
        rows.append(result)
    atomic(path,rows)
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    for p in ("inputs","complete"):
        g.verify(DEST/(p+".json"))
    receipt(OUT/"inputs.json",[Path(__file__),DEST/"complete.json"])
    keys = [r["id"] for r in load(DEST/"impulse.csv") if float(r["apo"])<2100]
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(one,keys),[])
    assert len(rows)==44
    save_csv(OUT/"sensitivity.csv",rows)
    receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"sensitivity.csv",*[OUT/(k+".json") for k in keys]])


if __name__=="__main__":
    main()

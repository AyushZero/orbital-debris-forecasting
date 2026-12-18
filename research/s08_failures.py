"""Diagnose the failed 2019 individual trajectories at two step sizes."""
from pathlib import Path
import numpy as np
import torch
from debris.fast_forecast import propagate
from debris.model import R
from research.s07_orbit import prefix,adjust,context,setup
from research.s08_import import SOURCE
from research.s08_fit import ROOT,load,read,g,receipt,save_csv
from debris.prepare import atomic,DAY

DEST = ROOT/"failures"


def main():
    base = ROOT/"strict/transfer"
    DEST.mkdir(exist_ok=True)
    sources = [base/"scores/complete.json",base/"prefix/complete.json",SOURCE/"complete.json"]
    for path in sources:
        g.verify(path)
    receipt(DEST/"inputs.json",sources+[Path(__file__),Path("debris/fast_forecast.py")])
    audit = {r["id"]:r for r in load(base/"prefix/audit.csv")}
    net,weather = setup()
    rows = []
    failed = [r for r in load(base/"scores/individual.csv")
              if r["method"]=="individual" and r["horizon"]=="30" and r["failed"]=="1"]
    for r in failed:
        k = r["id"]
        path = DEST/(k+".json")
        if not path.exists():
            x = np.load(SOURCE/"tracks"/(k+".npy"))
            origin = x[prefix(x)[0]]
            assert float(r["origin"])==origin[0]
            y = origin[1:7]
            if float(r["phase"]) or float(r["dp"]):
                y = adjust(y,float(r["phase"]),float(r["dp"]))
            dt = float(r["epoch"])-origin[0]
            env = context(weather,origin,dt,"persistence")
            batch = []
            for step in (60.,30.):
                last = 0.
                heights = [(np.linalg.norm(y[:3])-R)/1000]
                stops = [*np.arange(step,dt,step),dt]
                reason = "completed"
                try:
                    for t,s in zip(stops,propagate(net,torch.tensor(y),env,float(r["area"]),stops,step)):
                        heights.append((np.linalg.norm(s[:3].numpy())-R)/1000)
                        last = t
                except ArithmeticError as exc:
                    reason = str(exc)
                batch.append(dict(id=k,status=audit[k]["status"],perigee=audit[k]["perigee"],
                                  area=r["area"],step=step,days=last/DAY,reason=reason,
                                  last_km=heights[-1],min_km=min(heights),max_km=max(heights)))
            atomic(path,batch)
        rows.extend(read(path))
    assert len(rows)==2*len(failed)
    save_csv(DEST/"replay.csv",rows)
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"replay.csv",
                                  *[DEST/(r["id"]+".json") for r in failed]])


if __name__=="__main__":
    main()

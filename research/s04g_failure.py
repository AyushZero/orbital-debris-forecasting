"""Replay failed trajectories with finer output cadence and step."""
from pathlib import Path
import numpy as np
import torch
from debris.model import R
from debris.prepare import DAY
from research.s04g_score import setup, track, prefix, context, propagate
from research.s04g_state import ROOT, load, receipt, save_csv, g


def main():
    g.verify(ROOT/"report.json")
    models,weather = setup("cosmos1408")
    rows = []
    for r in load(ROOT/"cases.csv"):
        if not int(r["failures"]):
            continue
        x = track(r["cloud"],r["id"])
        s = x[prefix(x)[0]]
        dt = float(r["epoch"])-s[0]
        env = context(weather,s,dt,"persistence")
        for area in (.02,float(r["control"])):
            for step in (60.,30.):
                stops = [*np.arange(600.,dt,600.),dt]
                times,heights = [],[]
                failed = False
                try:
                    for t,y in zip(stops,propagate(models["fixed"],torch.tensor(s[1:7]),env,area,stops,step)):
                        times.append(t)
                        heights.append((np.linalg.norm(y.numpy()[:3])-R)/1000)
                except ArithmeticError:
                    failed = True
                rows.append(dict(id=r["id"],area=area,step=step,failed=int(failed),
                                 last_day=times[-1]/DAY,min_km=min(heights),last_km=heights[-1]))
    save_csv(ROOT/"replay.csv",rows)
    receipt(ROOT/"replay.json",[ROOT/"report.json",ROOT/"replay.csv",Path(__file__)])


if __name__=="__main__":
    main()

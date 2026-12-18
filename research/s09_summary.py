"""Summarize density and step sensitivity without selecting a model."""
from pathlib import Path
import numpy as np
from research.s09_physics import DEST,ROOT,g,load,read,save_csv,receipt


def main():
    for name in ("inputs","complete"):
        g.verify(DEST/(name+".json"))
    folder = ROOT/"diagnostics"
    folder.mkdir(exist_ok=True)
    impulse = load(DEST/"impulse.csv")
    runs = [r for a in impulse for r in read(DEST/(a["id"]+".json"))["scores"]]
    summary,paired,steps,work = [],[],[],[]
    for kind in ("tracked","synthetic"):
        ids = [r["id"] for r in impulse if (r["cloud"]=="synthetic")== (kind=="synthetic")
               and float(r["apo"])<2100]
        assert len(ids)==(10 if kind=="tracked" else 12)
        for key in ("local_profile","geo_profile","local_geo","static_rotating","near_perigee",
                    "worst_8","worst_32","worst_128"):
            values = [float(r[key]) for r in impulse if r["id"] in ids]
            work.append(dict(group=kind,key=key,minimum=min(values),median=np.median(values),maximum=max(values)))
        for area in ("fixed","selector" if kind=="tracked" else "high"):
            for mode in ("profile","geo","local"):
                batch = [r for r in runs if r["id"] in ids and r["area_mode"]==area and
                         r["mode"]==mode and r["step"]==60]
                assert len(batch)==len(ids)
                lower = [r["days"] for r in batch if r["status"]=="lower"]
                entry = dict(group=kind,area=area,mode=mode,n=len(ids),lower=len(lower),
                             upper=sum(r["status"]=="upper" for r in batch),
                             held=sum(r["held_blocks"] for r in batch),
                             lower_days=np.median(lower) if lower else None)
                if kind=="tracked":
                    km = np.array([r["km"] for r in batch])
                    entry.update(median=np.median(km),p90=np.quantile(km,.9),
                                 extremes=sum(10000<k<20000 for k in km))
                    if mode=="profile":
                        baseline = km
                    idx = np.random.default_rng(909).integers(0,len(ids),(10000,len(ids)))
                    bounds = np.quantile(np.median(km[idx],1)-np.median(baseline[idx],1),[.025,.975])
                    paired.append(dict(area=area,mode=mode,delta=np.median(km)-np.median(baseline),
                                       lower=bounds[0],upper=bounds[1],wins=sum(km<baseline)))
                summary.append(entry)
    for r in runs:
        if r["step"]!=30:
            continue
        q = next(s for s in runs if s["id"]==r["id"] and s["area_mode"]==r["area_mode"]
                 and s["mode"]=="local" and s["step"]==60)
        steps.append(dict(id=r["id"],area=r["area_mode"],fine=r["status"],coarse=q["status"],
                          difference_s=(q["days"]-r["days"])*86400,
                          separation_m=np.linalg.norm(np.subtract(q["position"],r["position"]))
                          if "position" in q and "position" in r else None))
    assert len(steps)==26 and all(s["status"]=="upper" for s in runs if s["apo"]>2100)
    files = [Path(__file__),DEST/"complete.json"]
    for key,rows in (("summary",summary),("paired",paired),("steps",steps),("work",work)):
        save_csv(folder/(key+".csv"),rows)
        files.append(folder/(key+".csv"))
    receipt(folder/"complete.json",files)
    print("max replay m",max(r.get("replay_m",0.) for r in runs))


if __name__=="__main__":
    main()

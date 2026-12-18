"""S23 controlled, paired release-time and cadence study."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from research import reconstruct as inv
from research.s05_release import ROOT as OLD, initial, breakup
from research.s18_train import o,seal

ROOT = Path("results/s23-v1")
EVENTS = {23:45.,24:120.,25:195.}
PANELS = ("hourly","late","contaminated")
JOBS = [(s,p) for p in PANELS for s in EVENTS]


def generate(seed):
    parent = initial(np.zeros(3)).tolist()
    mass,kicks,areas = breakup(seed,12,10.)
    np.testing.assert_allclose(mass.sum(),100.)
    np.testing.assert_allclose(mass@kicks,0,atol=1e-9)
    np.testing.assert_allclose(.5*mass@(kicks**2).sum(1),5000.)
    hours = np.arange(1,7)*3600.
    tracks,truth = [],[]
    for i,(m,dv,a) in enumerate(zip(mass,kicks,areas)):
        positions = inv.predict(parent,EVENTS[seed],dv,a,np.r_[hours,86400.],30.)
        obs = positions[:-1]+np.random.default_rng([seed,i,23]).normal(0,10,(6,3))
        tracks.append(dict(id=i,seconds=hours.tolist(),position_m=obs.tolist()))
        truth.append(dict(id=i,mass=m,dv=dv.tolist(),area=a,end=positions[-1].tolist()))
    return dict(parent=parent,window=[0.,240.],tracks=tracks),truth


def schedule(data,panel):
    tracks = []
    for t in data["tracks"]:
        x = np.array(t["position_m"])
        if panel=="contaminated" and t["id"]%4==0:
            x[4,1] += 300.
        n = 3 if panel=="late" else 6
        tracks.append(dict(id=t["id"],seconds=t["seconds"][-n:],position_m=x[-n:].tolist()))
    return dict(data,tracks=tracks)


def checkpoint(folder,name,compute):
    path = folder/(name+".json")
    receipt = folder/(name+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(path)
    value = compute()
    o.atomic(path,value)
    o.receipt(receipt,[ROOT/"locked.json",path])
    return value


def run(job):
    seed,panel = job
    folder = ROOT/f"{seed}-{panel}"
    folder.mkdir(exist_ok=True)
    data = o.read(ROOT/f"{seed}-{panel}.json")
    p,w = data["parent"],data["window"]
    inv.validate(data)
    def batch(name,delay=None,robust=False):
        return checkpoint(folder,name,lambda: [inv.fit(p,w,t,delay,robust) for t in data["tracks"]])
    results = {}
    for robust in ([False,True] if panel=="contaminated" else [False]):
        free,common = ("robust_free","robust") if robust else ("independent","common")
        results[free] = batch(free,robust=robust)
        delay,fallback = inv.consensus(results[free],w)
        results[common] = batch(common,delay,robust)
        for r in results[common]:
            r["fallback"] = int(fallback)
    results["midpoint"] = batch("midpoint",sum(w)/2)
    results["known"] = batch("known",EVENTS[seed])
    truth = o.read(ROOT/f"{seed}-truth.json")
    rows = []
    for method,estimates in results.items():
        for t,r in zip(truth,estimates,strict=True):
            assert t["id"]==r["id"]
            end = inv.predict(p,r["delay"],r["dv"],r["area"],[86400.])[0]
            rows.append(dict(seed=seed,panel=panel,method=method,id=r["id"],mass=t["mass"],
                corrupted=int(panel=="contaminated" and r["id"]%4==0),
                delay=r["delay"],timing_s=abs(r["delay"]-EVENTS[seed]),area=r["area"],
                area_pct=100*abs(r["area"]/t["area"]-1),end_m=np.linalg.norm(end-t["end"]),
                kick_error=np.linalg.norm(np.array(r["dv"])-t["dv"]),
                **{f"dv{i}":v for i,v in enumerate(r["dv"])},
                **{k:r.get(k,0) for k in ("failed","area_bound","time_bound","rms","nfev","fallback")}))
    o.save_csv(folder/"individual.csv",rows)
    seal(folder/"complete.json",[ROOT/"locked.json",folder/"individual.csv",*folder.glob("*.sha.json")])
    print(seed,panel,len(rows),flush=True)
    return rows


def main():
    ROOT.mkdir(exist_ok=True)
    o.g.verify(OLD/"complete.json")
    files = [Path(__file__),Path(inv.__file__),Path("S23_PROTOCOL.md"),OLD/"complete.json",
             Path("research/simulator.py"),Path("debris/fast_forecast.py"),Path("debris/model.py")]
    seal(ROOT/"inputs.json",files)
    if not (ROOT/"locked.json").exists():
        paths = []
        for seed in EVENTS:
            data,truth = generate(seed)
            for label,value in [("truth",truth),*((p,schedule(data,p)) for p in PANELS)]:
                path = ROOT/f"{seed}-{label}.json"
                o.atomic(path,value)
                paths.append(path)
        seal(ROOT/"locked.json",[ROOT/"inputs.json",*paths])
    o.g.verify(ROOT/"locked.json")
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(run,JOBS),[])
    assert len(rows)==504
    o.save_csv(ROOT/"individual.csv",rows)
    seal(ROOT/"complete.json",[ROOT/"locked.json",ROOT/"individual.csv",
                                *[ROOT/f"{s}-{p}/complete.json" for s,p in JOBS]])
    o.log("S23a sealed 504 fragment estimates across nine paired release panels.")


if __name__=="__main__":
    main()

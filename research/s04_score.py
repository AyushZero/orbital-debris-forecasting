"""Evaluate only frozen S04 choices, one restartable job per fragment."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import torch
from debris.run import prefix, context
from debris.prepare import atomic, DAY
from debris.model import Hybrid
from research.compiled_orbit import propagate
from research.catalogue_reference import label
from research.s04_fit import ROOT, PILOT, Path, data, g, read, load, seal, digest, log, save_csv


def rtn(pred, target):
    r,v = target[:3],target[3:]
    radial = r/np.linalg.norm(r)
    normal = np.cross(r,v)
    normal /= np.linalg.norm(normal)
    delta = (pred[:3]-r)/1000
    return [float(delta@axis) for axis in (radial,np.cross(normal,radial),normal)]


@lru_cache(None)
def setup(fold):
    torch.set_num_threads(1)
    models = {"fixed":Hybrid("fixed")}
    for m in ("encoder","joint"):
        net = Hybrid(m)
        state = torch.load(PILOT/fold/"seed0"/m/"checkpoint.pt",weights_only=True)
        net.load_state_dict(state["model"])
        models[m] = net.eval()
    return models,{int(k):v for k,v in read(data.CLEAN/"weather.json").items()}


@torch.no_grad()
def one(row):
    k = row["id"]
    p = ROOT/"scores"/(k+".json")
    if p.exists():
        return read(p)
    models,weather = setup("fengyun" if row["cloud"]=="fengyun" else "both2009")
    x = data.track(row["cloud"],k)
    i,features = prefix(x)
    j = label(x,i,30)
    assert x[i,0]==float(row["origin"]) and x[j,0]==float(row["epoch"])
    dt = x[j,0]-x[i,0]
    env = context(weather,x[i],dt,"persistence")
    stops = [*range(DAY,int(dt),DAY),dt]
    areas = {m:float(net.area(features)[0]) for m,net in models.items()}
    areas.update({m:float(row[m]) for m in ("scalar","median","control","tail")})
    cache,rows = {},[]
    for m,area in areas.items():
        net = models.get(m,models["fixed"])
        key = (m=="joint",area)
        if key not in cache:
            try:
                final = list(propagate(net,torch.tensor(x[i,1:7]),env,area,stops,60.))[-1]
                vec = rtn(final.numpy(),x[j,1:7])
                assert np.isfinite(vec).all()
                cache[key] = (float(np.linalg.norm(vec)),0,*vec)
            except ArithmeticError:
                cache[key] = (g.FAIL_KM,1,None,None,None)
        km,failed,r,t,n = cache[key]
        rows.append(dict(id=k,cloud=row["cloud"],method=m,area=area,km=km,failed=failed,
                         radial=r,along=t,normal=n))
    atomic(p,rows)
    return rows


def main():
    for name in ("inputs","frozen"):
        g.verify(ROOT/(name+".json"))
    dest = ROOT/"scores"
    paths = [ROOT/"frozen.json",Path(__file__),Path("research/compiled_orbit.py"),
             data.CLEAN/"weather.json",*sorted(Path("debris").glob("*.py"))]
    seal(dest/"inputs.json",{p.as_posix():digest(p) for p in paths})
    if (dest/"complete.json").exists():
        g.verify(dest/"complete.json")
        return
    refs = {r["id"]:r for r in load(data.REF/"events-30d.csv") if r["status"]=="ok"}
    choices = load(ROOT/"choices.csv")
    table = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i,(row,rows) in enumerate(zip(choices,pool.map(one,choices)),1):
            k = row["id"]
            assert len(rows)==7 and all(r["id"]==k for r in rows)
            assert float(row["epoch"])==float(refs[k]["epoch"])
            table.extend(rows)
            table.append(dict(id=k,cloud=row["cloud"],method="sgp4",area=None,
                         km=float(refs[k]["error_km"]),failed=0,radial=None,along=None,normal=None))
            if i%12==0:
                log(f"S04d Verified {i}/72 fragment checkpoints.")
    assert len(table)==576
    save_csv(dest/"individual.csv",table)
    files = [dest/"individual.csv",dest/"inputs.json",*[dest/(r["id"]+".json") for r in choices]]
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in files})


if __name__=="__main__":
    main()

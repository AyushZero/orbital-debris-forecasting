"""Training-only S12 manifests and prefix features."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from research.s11_origin import fit, historical, track, o

ROOT = Path("results/s12-v1")
DATA = ROOT/"data"
TOL = {1:.5, 3:1., 7:.5}


def split(rows):
    result = []
    for c in sorted({r["cloud"] for r in rows}):
        ids = sorted([r["id"] for r in rows if r["cloud"]==c],
                     key=lambda k:sha256(("S12/v1/"+k).encode()).digest())
        result.extend(dict(id=k,cloud=c,split="valid" if j<10 else "train") for j,k in enumerate(ids))
    assert len(set(r["id"] for r in result))==len(result)==146
    assert sum(r["split"]=="valid" for r in result)==30
    return result


def features(k,x,net,weather):
    f = o.read(o.data.OUT/"features"/(k+".json"))
    np.testing.assert_allclose(np.array(f["series"])[:,0],(x[:,0]-x[-1,0])/(14*o.DAY))
    args = o.inputs(net,historical(x,weather))
    code, _, area, d = fit(x,x[:,0]-x[0,0],args)
    base = [float(d[0]),float(d[1]),float(area)]
    return dict(series=f["series"],context=f["context"]+base+[int(code=="ok")],base=base,
                status=code,origin=x[-1,:7].tolist())


def one(r):
    k = r["id"]
    path = DATA/(k+".json")
    envpath = DATA/(k+".npz")
    if path.exists() and envpath.exists():
        return o.read(path)["coverage"]
    net,weather = o.setup()
    x = track(r["cloud"],k)
    i = o.prefix(x)[0]
    f = features(k,x[:i+1],net,weather)
    env = o.context(weather,x[i],8.*o.DAY,"persistence")
    tmp = DATA/(k+".tmp.npz")
    np.savez(tmp,*o.inputs(net,env)[0])
    tmp.replace(envpath)
    targets = {}
    t = (x[:,0]-x[i,0])/o.DAY
    for h,tol in TOL.items():
        j = int(np.argmin(abs(t-h)))
        if abs(t[j]-h)<=tol:
            assert j>i
            targets[str(h)] = x[j,:7].tolist()
    coverage = dict(**r,status=f["status"],**{"day"+str(h):int(str(h) in targets) for h in TOL})
    o.atomic(path,dict(**r,**f,targets=targets,coverage=coverage))
    return coverage


def main():
    DATA.mkdir(exist_ok=True,parents=True)
    source = o.OLD/"train.csv"
    rows = split([r for r in o.load(source) if r["split"]=="fit"])
    files = [source,Path(__file__),Path("S12_PROTOCOL.md"),o.data.CLEAN/"weather.json",
             *Path("debris").glob("*.py"),*[Path("research")/(m+".py") for m in
             ("s11_origin","s10_fit","s09_arcs","s07_orbit","s04g_state","compiled_orbit",
              "area2_data","area2_rollout","energy_area","s07_freeze")]]
    for r in rows:
        files.extend([o.data.CLEAN/(r["id"]+".npy"),o.data.OUT/"features"/(r["id"]+".json")])
    o.receipt(DATA/"inputs.json",files)
    o.save_csv(DATA/"split.csv",rows)
    with ProcessPoolExecutor(5) as pool:
        coverage = list(pool.map(one,rows))
    o.save_csv(DATA/"coverage.csv",coverage)
    o.receipt(DATA/"complete.json",[DATA/"inputs.json",DATA/"split.csv",DATA/"coverage.csv",
                                   *[DATA/(r["id"]+ext) for r in rows for ext in (".json",".npz")]])
    o.log("S12a1 split and coupled starts verified for 146 training histories.")


if __name__=="__main__":
    main()

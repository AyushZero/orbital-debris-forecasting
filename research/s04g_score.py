"""Paired forecasts. No endpoint vectors used in fitting."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from debris.prepare import DAY, atomic
from debris.run import prefix, context
from research.compiled_orbit import propagate
from research.catalogue_reference import label
from research.s04_score import setup, rtn
from research.s04g_state import ROOT, OLD, g, read, load, save_csv, receipt, fit, adjust
from research.s04g_freeze import fold, track, TRANSFER
from research.s04_fit import log

METHODS = ("fixed","fixed_fit","control","control_fit","control_p","control_full","joint","joint_fit")


@torch.no_grad()
def predict(row,x,features,weather,models,dt):
    env = context(weather,x[-1],dt,"persistence")
    stops = [*range(DAY,int(dt),DAY),dt]
    areas = dict(fixed=.02,control=float(row["control"]),joint=float(models["joint"].area(features)[0]))
    recent = x[x[:,0]>=x[-1,0]-7*DAY]
    out,cache = [],{}
    for method in METHODS:
        name,_,variant = method.partition("_")
        net = models["joint" if name=="joint" else "fixed"]
        area = areas[name]
        state = x[-1,1:7]
        history = x if variant=="full" else recent
        result = dict(status="raw",phase=0.,dp=0.)
        if variant:
            key = (name,len(history))
            if key not in cache:
                cache[key] = fit(history,net,area,weather)
            result = cache[key].copy()
            if variant=="p":
                result["phase"] = 0.
            if result["status"]=="ok":
                state = adjust(state,result["phase"],result["dp"])
        rec = dict(id=row["id"],cloud=row["cloud"],method=method,days=dt/DAY,
                   area=area,n=len(history),**result)
        try:
            final = list(propagate(net,torch.tensor(state),env,area,stops,60.))[-1].numpy()
        except ArithmeticError:
            final = None
        out.append((rec,final))
    return out


def one(row):
    k,c = row["id"],row["cloud"]
    path = ROOT/("transfer" if c==TRANSFER else "early")/(k+".json")
    if path.exists():
        return read(path)
    models,weather = setup(fold(c))
    x = track(c,k)
    i,features = prefix(x)
    j = label(x,i,30)
    assert x[i,0]==float(row["origin"]) and x[j,0]==float(row["epoch"])
    results = predict(row,x[:i+1],features,weather,models,x[j,0]-x[i,0])
    rows = []
    for rec,final in results:
        if final is None:
            rec.update(km=g.FAIL_KM,failed=1)
        else:
            vec = rtn(final,x[j,1:7])
            rec.update(km=float(np.linalg.norm(vec)),failed=0,radial=vec[0],along=vec[1],normal=vec[2])
        rows.append(rec)
    atomic(path,rows)
    return rows


def main():
    for p in (ROOT/"inputs.json",ROOT/"frozen.json",OLD/"frozen.json",ROOT/"audit/inputs.json"):
        g.verify(p)
    sources = [Path(__file__),ROOT/"frozen.json",*Path("debris").glob("*.py"),
               *[Path("research")/(m+".py") for m in ("s04g_state","s04_score","compiled_orbit","catalogue_reference")]]
    receipt(ROOT/"score-inputs.json",sources)
    with ProcessPoolExecutor(4) as pool:
        for name,n in (("early",96),("transfer",48)):
            folder = ROOT/name
            folder.mkdir(exist_ok=True)
            if (folder/"complete.json").exists():
                g.verify(folder/"complete.json")
                continue
            panel = [r for r in load(ROOT/"choices.csv") if (r["cloud"]==TRANSFER)==(name=="transfer")]
            assert len(panel)==n
            table = []
            for i,(r,group) in enumerate(zip(panel,pool.map(one,panel)),1):
                assert tuple(s["method"] for s in group)==METHODS and all(s["id"]==r["id"] for s in group)
                table.extend(group)
                if i%24==0:
                    log(f"S04g2b {name} verified {i}/{n} checkpoints.")
            save_csv(folder/"individual.csv",table)
            receipt(folder/"complete.json",[ROOT/"score-inputs.json",folder/"individual.csv",
                                           *[folder/(r["id"]+".json") for r in panel]])
            log(f"S04g2b {name} complete {len(table)} scores, {sum(r['failed'] for r in table)} forward failures.")


if __name__=="__main__":
    main()

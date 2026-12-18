"""Forecast from sealed prefix decisions. Keep missing labels out of fitting."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from research.s08_prefix import METHODS,ROOT,track,orbit,load,read,receipt,g,log,save_csv,atomic,DAY
from research.s08_fit import OLD


def one(job):
    panel,r = job
    k = r["id"]
    path = ROOT/panel/"scores"/(k+".json")
    if path.exists():
        return read(path)
    x = track(r["cloud"],k)
    i = orbit.prefix(x)[0]
    assert x[i,0]==r["origin"]
    idx = {h:j for h in (7,30) if (j:=orbit.label(x,i,h)) is not None}
    times = {h:x[j,0]-x[i,0] for h,j in idx.items()}
    scores = []
    if times:
        net,weather = orbit.setup()
        cache = {}
        for m,p in r["params"].items():
            cache.setdefault(tuple(p),m)
        unique = {m:p for p,m in cache.items()}
        predictions = orbit.predict(x[:i+1],r["area"],unique,net,weather,times)
        for m,p in r["params"].items():
            for h,j in idx.items():
                pred = predictions[cache[tuple(p)],h]
                rec = dict(id=k,cloud=r["cloud"],origin=r["origin"],epoch=float(x[j,0]),
                           days=times[h]/DAY,horizon=h,method=m,phase=p[0],dp=p[1],
                           area=r["area"]*(1+p[2]),failed=int(pred is None),km=g.FAIL_KM)
                if pred is not None:
                    vec = orbit.rtn(pred,x[j,1:7])
                    rec.update(km=float(np.linalg.norm(vec)),radial=vec[0],along=vec[1],normal=vec[2])
                scores.append(rec)
    result = dict(id=k,cloud=r["cloud"],match7=int(7 in idx),match30=int(30 in idx),scores=scores)
    atomic(path,result)
    return result


def main(panel):
    dest = ROOT/panel/"scores"
    dest.mkdir(parents=True,exist_ok=True)
    base = dest.parent/"prefix"
    for name in ("inputs","complete"):
        g.verify(base/(name+".json"))
    receipt(dest/"inputs.json",[Path(__file__),base/"complete.json",Path("research/catalogue_reference.py"),
                                  Path("research/s04_score.py")])
    choices = read(base/"decisions.json")
    if panel=="dev":
        indices = {r["id"]:r["index"] for r in load(dest.parent/"model/choices.csv")}
        grid = {r["id"]:r for r in load(OLD/"train.csv")}
    coverage,table = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,(r,out) in enumerate(zip(choices,pool.map(one,[(panel,r) for r in choices])),1):
            assert out["id"]==r["id"]
            scores = out.pop("scores")
            for h in (7,30):
                group = [s for s in scores if s["horizon"]==h]
                assert [s["method"] for s in group]==(list(METHODS) if out[f"match{h}"] else [])
                assert all(s["id"]==r["id"] for s in group)
            if panel=="dev":
                k = r["id"]
                s = next(s for s in scores if s["method"]=="selector" and s["horizon"]==30)
                np.testing.assert_allclose(s["km"],float(grid[k][indices[k]] or g.FAIL_KM),rtol=1e-9,atol=1e-6)
            table.extend(scores)
            coverage.append(out)
            if i%24==0:
                log(f"S08 {panel} {i}/{len(choices)} forecast checkpoints checked.")
    save_csv(dest/"coverage.csv",coverage)
    save_csv(dest/"individual.csv",table)
    receipt(dest/"complete.json",[dest/"inputs.json",dest/"coverage.csv",dest/"individual.csv",
                                  *[dest/(r["id"]+".json") for r in choices]])
    log(f"S08 {panel} {len(table)} scores, {sum(s['failed'] for s in table)} failures.")


if __name__=="__main__":
    main(sys.argv[1])

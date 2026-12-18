"""Estimate historical parameters first, then apply a causal shared scale."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import sys
import numpy as np
from research import s07_orbit as orbit
from research.s07_freeze import DEST,EVENT,track
from research.s08_fit import ROOT,load,read,receipt,data,g,log,save_csv
from debris.prepare import DAY,atomic

METHODS = ("fixed","selector","state","individual","shared","pooled","neutral")


def fit_one(job):
    panel,row = job
    folder = ROOT/panel/"prefix"
    path = folder/(row["id"]+".json")
    if path.exists():
        return read(path)
    net,weather = orbit.setup()
    x = track(row["cloud"],row["id"])
    x = x[:orbit.prefix(x)[0]+1]
    assert x[-1,0]==float(row["origin"])
    area = float(row["area"])
    record = dict(id=row["id"],cloud=row["cloud"],origin=float(x[-1,0]),
                  available=float(x[0,0]+14*DAY),area=area)
    original = orbit.solve
    def capture(J,b,a,cols):
        if len(cols)==3:
            record.update(J=J.tolist(),b=b.tolist())
        return original(J,b,a,cols)
    with patch.object(orbit,"solve",capture):
        info,params = orbit.estimate(x,area,net,weather)
    other,neutral = orbit.estimate(x,.08,net,weather)
    record.update(info=info,neutral_status=other["status"],neutral=neutral["coupled"].tolist(),
                  state=params["state"].tolist(),individual=params["coupled"].tolist())
    atomic(path,record)
    return record


def donors(r,population):
    return [q for q in population if q["id"]!=r["id"] and q["cloud"]==r["cloud"]
            and q["available"]<=r["origin"] and q["info"]["status"]=="ok"]


def conditional(r,ratio):
    if r["info"]["status"]!="ok":
        return np.zeros(3)
    a = r["area"]
    da = np.clip(ratio,max(.1,.002/a),min(2.5,.2/a))-1
    J,b = np.asarray(r["J"]),np.asarray(r["b"])
    p = orbit.solve(J,b+J[:,2]*da,a,[0,1])
    p[2] = da
    return p


def decide(r,population):
    peers = donors(r,population)
    shared = float(np.median([1+q["individual"][2] for q in peers])) if len(peers)>=3 else 1.
    individual = 1+r["individual"][2]
    params = dict(fixed=[0.,0.,.02/r["area"]-1],selector=[0.,0.,0.],state=r["state"],
                  individual=r["individual"],shared=conditional(r,shared).tolist(),
                  pooled=conditional(r,np.sqrt(individual*shared)).tolist())
    phase,dp,da = r["neutral"]
    params["neutral"] = [phase,dp,.08*(1+da)/r["area"]-1]
    if r["info"]["status"]=="ok":
        np.testing.assert_allclose(conditional(r,individual),r["individual"],atol=1e-5,rtol=1e-7)
    return dict(id=r["id"],cloud=r["cloud"],origin=r["origin"],area=r["area"],
                available=r["available"],peers=[q["id"] for q in peers],ratio=shared,
                info=r["info"],neutral_status=r["neutral_status"],params=params)


def main(panel):
    folder = ROOT/panel/"prefix"
    folder.mkdir(parents=True,exist_ok=True)
    model = ROOT/panel/"model"
    for name in ("inputs","complete"):
        g.verify(model/(name+".json"))
    rows = load(model/"choices.csv")
    sources = [Path(__file__),Path(orbit.__file__),model/"complete.json",data.CLEAN/"weather.json",
               *Path("debris").glob("*.py"),*[Path("research")/(m+".py") for m in
               ("s04g_state","compiled_orbit","s07_freeze","area2_rollout")]]
    paths = [(DEST/"tracks" if r["cloud"]==EVENT else data.CLEAN)/(r["id"]+".npy") for r in rows]
    receipt(folder/"inputs.json",sources+paths)
    with ProcessPoolExecutor(5) as pool:
        records = []
        for i,(r,result) in enumerate(zip(rows,pool.map(fit_one,[(panel,r) for r in rows])),1):
            assert r["id"]==result["id"] and result["area"]==float(r["area"])
            records.append(result)
            if i%32==0:
                log(f"S08 {panel} {i}/{len(rows)} prefix checkpoints verified.")
    decisions = [decide(r,records) for r in records]
    if (folder/"decisions.json").exists():
        assert read(folder/"decisions.json")==decisions
    else:
        atomic(folder/"decisions.json",decisions)
    table = []
    for r in decisions:
        table.append(dict(id=r["id"],cloud=r["cloud"],donors=len(r["peers"]),shared_ratio=r["ratio"],
                          neutral_status=r["neutral_status"],**r["info"],
                          **{m:r["area"]*(1+p[2]) for m,p in r["params"].items()}))
    save_csv(folder/"audit.csv",table)
    receipt(folder/"complete.json",[folder/"inputs.json",folder/"decisions.json",folder/"audit.csv",
                                    *[folder/(r["id"]+".json") for r in rows]])
    log(f"S08 {panel} froze {len(rows)} prefix fits, {sum(r['donors']>=3 for r in table)} with 3+ donors.")


if __name__=="__main__":
    main(sys.argv[1])

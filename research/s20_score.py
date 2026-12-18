"""Score only locked historical decisions and verify existing controls."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from research.s20_fit import ROOT, OLD, o, METHODS, seal, records, prefix, split, forecast, error

REFERENCE = Path("results/s19-v1/report")


def one(job):
    r,choices = job
    k,panel = r["id"],r["panel"]
    folder = ROOT/panel/"score"
    path = folder/(k+".json")
    receipt = folder/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(path)
    x = prefix(r)
    if panel=="full":
        track = np.load(o.data.CLEAN/(k+".npy"))
        target = track[o.label(track,len(x)-1,30)]
    else:
        target = x[-1]
        x = split(x)
    dt = target[0]-x[-1,0]
    assert dt>=2*o.DAY
    params = {}
    for c in choices:
        assert c["id"]==k and c["origin"]==x[-1,0]
        assert c["inner_end"] is None or c["inner_end"]<=x[-1,0]-2*o.DAY
        params[c["method"]] = tuple(c[a] for a in ("shift","dp","drag","solar"))
    assert tuple(params)==METHODS
    assert params["selected"]==params[choices[0]["choice"]]
    preds = forecast(x[-1],dt,params)
    scores = [dict(**c,days=dt/o.DAY,failed=int(preds[c["method"]] is None),
                   km=error(preds[c["method"]],target)) for c in choices]
    o.atomic(path,scores)
    o.receipt(receipt,[folder/"inputs.json",path])
    return scores


def main(panel):
    assert panel in ("source","collision","full")
    fit = ROOT/panel/"fit"
    folder = ROOT/panel/"score"
    folder.mkdir(exist_ok=True)
    rows = records(panel)
    files = [fit/"complete.json",fit/"inputs.json",OLD/"complete.json",REFERENCE/"complete.json",
             *[fit/(r["id"]+".sha.json") for r in rows]]
    for p in files:
        o.g.verify(p)
    seal(folder/"inputs.json",files+[Path(__file__)])
    jobs = [(r,o.read(fit/(r["id"]+".json"))) for r in rows]
    with ProcessPoolExecutor(5) as pool:
        scores = sum(pool.map(one,jobs),[])
    assert len(scores)==len(jobs)*len(METHODS)
    checks = []
    if panel=="full":
        prior = {r["id"]:r for r in o.load(REFERENCE/"objects.csv")}
        for s in scores:
            if s["method"] in ("raw","coupled"):
                checks.append((s["km"],float(prior[s["id"]][s["method"]+"_km"])))
    else:
        prior = {(r["id"],r["method"]):r for r in o.load(OLD/"individual.csv")}
        for s in scores:
            if s["group"]=="original" and s["method"] in ("raw","state","coupled"):
                before = prior[s["id"],"control" if s["method"]=="raw" else s["method"]]
                assert s["days"]==float(before["days"])
                checks.append((s["km"],float(before["km"])))
    assert len(checks)==dict(source=123,collision=315,full=210)[panel]
    diffs = np.array(checks)
    np.testing.assert_allclose(diffs[:,0],diffs[:,1],rtol=1e-8,atol=1e-5)
    o.save_csv(folder/"individual.csv",scores)
    seal(folder/"complete.json",[folder/"inputs.json",folder/"individual.csv",
                                 *[folder/(r["id"]+".sha.json") for r in rows]])
    o.log(f"S20 {panel} sealed {len(scores)} scores and verified {len(checks)} reference distances.")


if __name__=="__main__":
    main(sys.argv[1])

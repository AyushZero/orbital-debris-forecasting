"""Select by prefix geometry and salted hash before checking future availability."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import torch
from debris.model import elements,R
from research.s08_run import (ROOT as PREV,DEST,EVENT,EVENT_START,EARLY,DAY,utc,exclusions,
                              data,features,read,load,save_csv,receipt,g,log,OLD,atomic)
from research.s08_check import PANELS
from research.s08_fit import FACTORS,forward
from research.s09_arcs import ROOT,track,prefix,orbit

OUT = ROOT/"selection"


def rank(k):
    return sha256(("S09/phase/v1/"+k).encode()).digest()


def sample(rows,count):
    assert len(rows)>=count and count%2==0
    ordered = sorted(rows,key=lambda r:(r["peri"],rank(r["id"])))
    n = count//2
    return [dict(r,stratum="low") for r in ordered[:n]]+[
        dict(r,stratum="hash") for r in sorted(ordered[n:],key=lambda r:rank(r["id"]))[:n]]


@torch.no_grad()
def infer(rows,transfer):
    model = OLD if transfer else PREV/"dev/model"
    training = load(model/"train.csv")
    meta = {r["id"]:r for r in load(g.ROOT/"selection.csv")}
    assert forward([meta[r["id"]] for r in training],rows)
    feats = [read(data.OUT/"features"/(r["id"]+".json")) for r in training]
    feats += [read(OUT/"features"/(r["id"]+".json")) for r in rows]
    n = len(training)
    assert n==(146 if transfer else 41)
    inputs,norm = g.tensors(feats,list(range(n)))
    assert norm==read(model/"norm.json")
    probabilities = []
    for seed in range(5):
        net = g.Selector()
        net.read[-1] = torch.nn.Linear(16,8)
        net.double()
        state = torch.load(model/"fit"/f"control-{seed}.pt",weights_only=True)
        assert state["epoch"]==120
        net.load_state_dict(state["model"])
        probabilities.append(net(*inputs).numpy()[n:])
    for i,j in enumerate(np.mean(probabilities,axis=0).argmax(1)):
        rows[i].update(index=j,area=np.clip(feats[n+i]["prior"]*FACTORS[j],.002,.2))


def main():
    torch.set_num_threads(1)
    folder = OUT/"features"
    folder.mkdir(parents=True,exist_ok=True)
    blocked,files = exclusions()
    for panel in PANELS:
        path = PREV/panel/"model/choices.csv"
        files.append(path)
        blocked.update(r["id"] for r in load(path))
    for model in (OLD,PREV/"dev/model"):
        files += [model/"train.csv",model/"norm.json",*model.glob("fit/control-*.pt")]
    sources = [data.RAW/"gp-annual-2009.csv",data.RAW/"gp-annual-2010.csv",DEST/"elements.csv"]
    files += [Path(__file__),Path("S09B_PROTOCOL.md"),Path("research/s08_run.py"),*sources,
              data.CLEAN/"index.json",data.CLEAN/"weather.json",DEST/"complete.json",g.ROOT/"selection.csv"]
    g.verify(DEST/"complete.json")
    index = read(data.CLEAN/"index.json")
    rows,flow = [],[]
    for c in (*EARLY,EVENT):
        keys = ([p.stem for p in (DEST/"tracks").glob("*.npy")] if c==EVENT else
                [k for k,v in index.items() if v==c])
        end = EVENT_START+120*DAY if c==EVENT else utc("2011-01-01")
        count = 64 if c==EVENT else 32
        pool = []
        for k in sorted(set(keys)-blocked):
            x = track(c,k)
            p = prefix(x)
            if not p or x[p[0],0]+31*DAY>=end:
                continue
            r = x[p[0]]
            y = elements(torch.tensor(r[1:7])).numpy()
            peri = (y[0]/(1+np.hypot(y[1],y[2]))-R)/1000
            pool.append(dict(id=k,cloud=c,origin=r[0],peri=peri))
        rows.extend(sample(pool,count))
        flow.append(dict(cloud=c,tracks=len(keys),remaining=len(set(keys)-blocked),eligible=len(pool),chosen=count))
    assert len(rows)==len({r["id"] for r in rows})==128 and not blocked.intersection(r["id"] for r in rows)
    files += [(DEST/"tracks" if r["cloud"]==EVENT else data.CLEAN)/(r["id"]+".npy") for r in rows]
    receipt(OUT/"inputs.json",files)
    save_csv(OUT/"flow.csv",flow)
    if (OUT/"ids.json").exists():
        assert read(OUT/"ids.json")==rows
    else:
        atomic(OUT/"ids.json",rows)
    receipt(OUT/"locked.json",[OUT/"inputs.json",OUT/"ids.json",OUT/"flow.csv"])
    wanted,coverage = {},[]
    for r in rows:
        k = r["id"]
        x = track(r["cloud"],k)
        i = prefix(x)[0]
        coverage.append(dict(**r,**{f"match{h}":int(orbit.label(x,i,h) is not None) for h in (7,30)}))
        if not (folder/(k+".json")).exists():
            wanted[k] = dict.fromkeys(x[:i+1,0])
    save_csv(OUT/"coverage.csv",coverage)
    log(f"S09b2 128 IDs locked. Matches 7d {sum(r['match7'] for r in coverage)}, 30d {sum(r['match30'] for r in coverage)}.")
    if wanted:
        features(wanted,sources,folder)
    for panel in ("collision","transfer"):
        subset = [r for r in rows if (r["cloud"]==EVENT)==(panel=="transfer")]
        infer(subset,panel=="transfer")
        save_csv(OUT/(panel+".csv"),subset)
    receipt(OUT/"complete.json",[OUT/"locked.json",*OUT.glob("*.csv"),*folder.glob("*.json")])


if __name__=="__main__":
    main()

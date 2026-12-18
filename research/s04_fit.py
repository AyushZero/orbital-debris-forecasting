"""S04 split, train, and freeze choices before evaluation."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from research import g_fit as g
from research.g_grid import data, load, read, seal, save_csv, digest, log, FACTORS
from research.extension import rank

ROOT = Path("results/s04-v1")
PILOT = Path("results/pilot-compiled-v1")


def selection():
    manifests = list(PILOT.glob("*/seed0/*/manifest.json"))
    extensions = list(Path("results/extension").glob("*/n64/manifest.json"))
    excluded = set()
    for p in manifests:
        m = read(p)
        excluded.update(m["train"] + m["test"])
    for p in extensions:
        excluded.update(read(p)["ids"])
    grid = load(g.ROOT/"grid.csv")
    train = [r for r in grid if r["split"]=="fit" and r["id"] not in excluded]
    blocked = excluded.union(r["id"] for r in load(g.ROOT/"selection.csv"))
    pool = load(data.REF/"events-30d.csv")
    test, flow = [], []
    for c in data.EARLY:
        parent = [r for r in pool if r["cloud"]==c]
        eligible = [r for r in parent if r["status"]=="ok"]
        usable = sorted((r for r in eligible if r["id"] not in blocked),key=lambda r:rank(r["id"]))
        flow.append(dict(cloud=c,parent=len(parent),eligible=len(eligible),available=len(usable),
                         fit=sum(r["cloud"]==c for r in train),selected=24))
        for r in usable[:24]:
            test.append(dict(id=r["id"],cloud=c,origin=float(r["origin"]),epoch=float(r["epoch"])))
    assert len(train)==146 and len(test)==72 and len({r["id"] for r in train+test})==218
    return train,test,flow,manifests+extensions


def costs(errors):
    base = np.log1p(errors)+.05*np.log(FACTORS)**2
    return {"control":base, "tail":base+errors/1000}


def main():
    torch.set_num_threads(1)
    for name in ("fit","features","scores"):
        (ROOT/name).mkdir(exist_ok=True,parents=True)
    g.verify(g.ROOT/"inputs.json")
    g.verify(g.ROOT/"grid-complete.json")
    train,test,flow,paths = selection()
    sources = sorted(data.RAW.glob("gp-annual-20[01]*.csv"))
    paths += [Path(__file__),Path("S04_PROTOCOL.md"),g.ROOT/"inputs.json",g.ROOT/"grid-complete.json",
              data.REF/"events-30d.csv",Path(g.__file__),Path("research/area2_fit.py")]
    paths += [data.CLEAN/(r["id"]+".npy") for r in test]
    paths += [PILOT/f/"seed0"/m/"checkpoint.pt" for f in ("fengyun","both2009") for m in ("encoder","joint")]
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
    if (ROOT/"frozen.json").exists():
        g.verify(ROOT/"frozen.json")
        return
    save_csv(ROOT/"flow.csv",flow)
    save_csv(ROOT/"test.csv",test)
    save_csv(ROOT/"train.csv",train)
    log("S04b Verified G inputs, isolated 146 fit and 72 test IDs. Extracting prefixes.")
    pending = [r for r in test if not (ROOT/"features"/(r["id"]+".json")).exists()]
    if pending:
        sats = data.extract(pending,sources)
        weather = {int(k):v for k,v in read(data.CLEAN/"weather.json").items()}
        for r in pending:
            k = r["id"]
            data.atomic(ROOT/"features"/(k+".json"),data.features(sats[k],weather))
    feats = [read((data.OUT if i<len(train) else ROOT)/"features"/(r["id"]+".json"))
             for i,r in enumerate(train+test)]
    ids = list(range(len(train)))
    inputs,norm = g.tensors(feats,ids)
    seal(ROOT/"norm.json",norm)
    errors = np.array([[float(r[str(i)] or g.FAIL_KM) for i in range(8)] for r in train])
    objectives = costs(errors)
    macro = np.mean([np.median(errors[[r["cloud"]==c for r in train]],axis=0) for c in data.EARLY],axis=0)
    choices = {k:np.full(len(test),i) for k,i in
               (("scalar",objectives["control"].mean(0).argmin()),("median",macro.argmin()))}
    with patch.object(g,"ROOT",ROOT), patch.object(g,"log",lambda s: log(s.replace("G02","S04c"))):
        for name,obj in objectives.items():
            probs = [g.fit_seed(name,s,inputs,torch.tensor(obj),ids)[len(train):] for s in range(5)]
            choices[name] = np.mean(probs,axis=0).argmax(1)
    rows = []
    for i,r in enumerate(test):
        prior = feats[len(train)+i]["prior"]
        rows.append(dict(**r,prior=prior,**{k:float(np.clip(prior*FACTORS[v[i]],.002,.2))
                                         for k,v in choices.items()}))
    save_csv(ROOT/"choices.csv",rows)
    files = [ROOT/"inputs.json",ROOT/"norm.json",*ROOT.glob("*.csv"),*ROOT.glob("features/*.json"),*ROOT.glob("fit/*.pt")]
    seal(ROOT/"frozen.json",{p.as_posix():digest(p) for p in files})
    log("S04c Both selectors trained. Ten checkpoints and choices frozen before propagation.")


if __name__=="__main__":
    main()

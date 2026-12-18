"""Fit the frozen S20 rule and replay guarded S13 before matching timestamps."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research import s20_fit as base
from research.s08_run import features
from research.s22_lock import ROOT,LOCK,DEST,history,nn,o,seal

FIT = ROOT/"fit"
METHODS = ("coupled","wide","selected","s13")


def one(r):
    k = r["id"]
    path = FIT/(k+".json")
    receipt = FIT/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(path)
    x = history(k)
    assert x[-1,0]==r["origin"] and len(x)==r["n"]
    f = o.read(FIT/"features"/path.name)
    np.testing.assert_allclose(np.array(f["series"])[:,0],(x[:,0]-x[-1,0])/(14*o.DAY))
    inner = base.choose(x)
    info,params = base.fit(x)
    if info["status"]!="ok":
        inner["choice"] = "coupled"
    shift,dp,d,s = params["coupled"]
    assert d==s
    b = [shift,dp,d*base.AREA]
    row = dict(id=k,base=b,status=info["status"],series=f["series"],
               context=f["context"]+b+[int(info["status"]=="ok")],
               inner=inner,coupled=params["coupled"],wide=params["wide"],
               selected=params[inner["choice"]])
    o.atomic(path,row)
    o.receipt(receipt,[FIT/"features.json",path])
    return row


@torch.no_grad()
def replay(rows):
    train = [r for r in nn.fold()[0] if r["split"]=="train"]
    assert len(train)==41 and all(r["cloud"]=="fengyun" for r in train)
    x,norm = nn.tensors(train+rows,list(range(len(train))))
    corrections = []
    for seed in nn.SEEDS:
        folder = nn.FIT/f"short-joint-{seed}"
        path = folder/"epoch-6.pt"
        checkpoint = torch.load(path,weights_only=True)
        assert checkpoint["norm"]==norm and checkpoint["schedule"]=="short"
        model,_,_ = nn.restore(path,"joint",seed)
        estimates = [nn.physical(np.array(r["base"]),v)
                     for r,v in zip(train+rows,model(*x).numpy(),strict=True)]
        old = {r["id"]:r for r in o.load(folder/"choices.csv")}
        for r,p in zip(train,estimates):
            np.testing.assert_allclose(p,[float(old[r["id"]][a]) for a in ("shift","dp","area")],
                                       rtol=0,atol=1e-10)
        corrections.append(estimates[len(train):])
    for r,(shift,dp,area) in zip(rows,np.mean(corrections,axis=0),strict=True):
        ratio = area/base.AREA
        r["s13"] = [shift,dp,ratio,ratio] if r["status"]=="ok" else r["coupled"]


def main():
    torch.set_num_threads(1)
    folder = FIT/"features"
    folder.mkdir(parents=True,exist_ok=True)
    paths = [LOCK/"inputs.json",LOCK/"complete.json",DEST/"complete.json",
             base.ROOT/"full/fit/inputs.json",nn.FIT/"inputs.json",
             *[nn.FIT/f"short-joint-{k}/complete.json" for k in nn.SEEDS]]
    for p in paths:
        o.g.verify(p)
    seal(FIT/"inputs.json",paths+[Path(__file__),Path("research/s12_model.py"),
                                  Path("research/s13_train.py"),Path("research/s20_fit.py")])
    rows = o.read(LOCK/"ids.json")
    if not (FIT/"features.json").exists():
        wanted = {r["id"]:dict.fromkeys(history(r["id"])[:,0]) for r in rows}
        features(wanted,[DEST/"elements.csv"],folder)
    seal(FIT/"features.json",[FIT/"inputs.json",*[folder/(r["id"]+".json") for r in rows]])
    with ProcessPoolExecutor(5) as pool:
        fitted = list(pool.map(one,rows))
    replay(fitted)
    frozen = {r["id"]:{k:r[k] for k in (*METHODS,"status","inner")} for r in fitted}
    path = FIT/"choices.json"
    if path.exists():
        assert o.read(path)==frozen
    else:
        o.atomic(path,frozen)
    seal(FIT/"complete.json",[FIT/"features.json",path,*FIT.glob("*.sha.json")])
    o.log(f"S22b locked {len(frozen)} sets of parameters. S13 replay verified on 41 source prefixes per seed.")


if __name__=="__main__":
    main()

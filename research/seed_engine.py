"""Scoped acceleration for the existing pilot runner. No edits to original code or data."""
from pathlib import Path
from unittest.mock import patch
import contextlib
from functools import lru_cache
import json
import torch
import numpy as np
from debris import run as reference
from debris import fast_forecast
from debris.prepare import CLEAN
from debris.report import read
from research.compiled_orbit import gradients,propagate

TAG="pilot-compiled-v1"
ROOT=Path("results")/TAG
ORDER=("cosmos1408","fengyun","both2009","iridium","cosmos2251")
MODELS=("fixed","density","encoder","joint")
MODES=("persistence","observed")


def fit(net,opt,track,i,features,weather,step):
    row,target=track[i:i+2]
    env=reference.context(weather,row,target[0]-row[0],"observed")
    opt.zero_grad()
    loss=gradients(net,row,target,features,env,step)
    torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    return loss


@contextlib.contextmanager
def accelerated():
    previous=torch.get_num_threads()
    torch.set_num_threads(1)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    original=reference.context
    @lru_cache(maxsize=192)
    def cached(row,dt,mode):
        return original(weather,np.array(row),dt,mode)
    def context(actual,row,dt,mode):
        if weather!=actual:
            raise ValueError("Unexpected weather change")
        return cached(tuple(row),dt,mode)
    try:
        with patch.object(reference,"fit_one",fit),patch.object(reference,"context",context),patch.object(fast_forecast,"propagate",propagate):
            yield
    finally:
        torch.set_num_threads(previous)


def job(fold,seed,model):
    args=reference.parser().parse_args(["--tag",TAG,"--fold",fold,"--seed",str(seed),"--limit","3",
                                          "--model",model,"--fast","--weather",*MODES])
    args.engine_hash=reference.fingerprint([Path(__file__),Path("research/compiled_orbit.py")])
    parent=ROOT/fold/f"seed{seed}"
    dest=parent/model
    dest.mkdir(parents=True,exist_ok=True)
    with (dest/"run.log").open("a",encoding="utf8") as stream,contextlib.redirect_stdout(stream):
        reference.run(args)
    return parent


def parity(parent,model):
    base=Path("results/pilot")/parent.parent.name/parent.name/model
    here=parent/model
    settings=read(here/"manifest.json")
    assert read(base/"manifest.json")=={**{k:v for k,v in settings.items() if k!="engine_hash"},"tag":"pilot"}
    max_weight=max_position=max_loss=0.
    if model!="fixed":
        a,b=[torch.load(d/"checkpoint.pt",weights_only=True) for d in (base,here)]
        assert (a["cursor"],a["updates"])==(b["cursor"],b["updates"])
        max_weight=max(float(torch.max(abs(a["model"][k]-b["model"][k]))) for k in a["model"])
        for i in range(a["cursor"]):
            x,y=[read(d/f"train-{i}.json") for d in (base,here)]
            assert (x["key"],x["failed"],len(x["loss"]))==(y["key"],y["failed"],len(y["loss"]))
            max_loss=max([max_loss]+[abs(u-v) for u,v in zip(x["loss"],y["loss"])])
    for mode in MODES:
        for k in settings["test"]:
            a,b=[read(d/mode/f"{k}.json") for d in (base,here)]
            for h,r in a.items():
                assert r["status"]==b[h]["status"]
                if r["status"]=="ok":
                    assert r["days"]==b[h]["days"]
                    max_position=max(max_position,float(np.linalg.norm(np.array(r["position_m"])-b[h]["position_m"])))
    return dict(weight=max_weight,position_m=max_position,loss=max_loss)


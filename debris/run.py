"""One reproducible pilot fold per invocation. Restart with identical arguments."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import torch
from .prepare import CLEAN, DAY, DATES, atomic
from .model import Hybrid, FORCES, MU, R
from .environment import environment, sample
from torch.utils.checkpoint import checkpoint

FOLDS = {k:[k] for k in DATES} | {"both2009":["iridium","cosmos2251"]}
HORIZONS = (30,90,180)


def prefix(track):
    n = np.searchsorted(track[:,0],track[0,0]+14*DAY,side="right")
    if n < 3 or track[n-1,0]-track[0,0] < 7*DAY:
        return None
    x = track[:n]
    radius = np.linalg.norm(x[:,1:4],axis=1)
    a = 1/(2/radius-(x[:,4:7]**2).sum(1)/MU)
    features = np.column_stack(((x[:,0]-x[0,0])/(14*DAY),(a-R)/1e6,
                                (a-a[0])/1e4,np.arcsinh(x[:,7]*1e4)))
    return n-1, torch.tensor(features,dtype=torch.float64)


def arcs(track, start, hours):
    for i in range(start,len(track)-1):
        dt = track[i+1,0]-track[i,0]
        if 600 <= dt <= hours*3600:
            yield i


def context(weather,row,dt,mode):
    n = np.cross(row[1:4], row[4:7])
    inc = math.acos(np.clip(n[2]/np.linalg.norm(n),-1,1))
    return environment(weather,row[0],dt,inc,mode)


def fit_one(net, opt, track, i, features, weather, step):
    row, target = track[i:i+2]
    dt = target[0]-row[0]
    env = context(weather,row,dt,"observed")
    opt.zero_grad()
    area, offset = net.area(features)
    pred = torch.tensor(row[1:7])
    # Recompute 32-step blocks during backward to bound memory on day-long arcs.
    start = 0.
    while start < dt:
        end = min(dt,start+32*step)
        def block(x, a, left=start, right=end):
            return next(net.propagate(x,env,a,[right],step,start=left))
        if dt > 32*step:
            pred = checkpoint(block,pred.requires_grad_(),area,use_reentrant=True)
        else:
            pred = block(pred,area)
        start = end
    err = (pred[:3]-torch.tensor(target[1:4]))/1000
    # Evaluate the density penalty at the initial state, even for short noisy arcs.
    feat = sample(env,0,(np.linalg.norm(row[1:4])-R)/1000*torch.ones((),dtype=torch.float64))[3]
    loss = torch.log1p(err.square().sum())+.01*(offset.square()+net.correction(feat).square())
    loss.backward()
    torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    return loss.item()


def matches(track, i):
    t = track[:,0]-track[i,0]
    for h in HORIZONS:
        j = int(np.argmin(abs(t-h*DAY)))
        if abs(t[j]-h*DAY) <= DAY:
            yield h,j


@torch.no_grad()
def forecast(net, track, weather, mode, step, path, *, fast=False):
    if path.exists():
        return
    prog = path.with_suffix(".progress")
    result = {str(h):dict(status="missing") for h in HORIZONS}
    info = prefix(track)
    if info is None:
        atomic(path,{str(h):dict(status="short_prefix") for h in HORIZONS})
        return
    i, features = info
    row = track[i]
    area, _ = net.area(features)
    labels = dict(matches(track,i))
    if not labels:
        atomic(path,result)
        return
    t, x = 0., torch.tensor(row[1:7])
    if prog.exists():
        saved = json.loads(prog.read_text())
        result, t, x = saved["result"], saved["t"], torch.tensor(saved["x"],dtype=torch.float64)
    end = track[max(labels.values()),0]-row[0]
    env = context(weather,row,end,mode)
    times = {track[j,0]-row[0]:str(h) for h,j in labels.items()}
    stops = sorted(s for s in set(times) | set(range(DAY,int(end),DAY)) if s>t)
    if fast:
        from .fast_forecast import propagate
        trajectory = propagate(net,x,env,area,stops,step,start=t)
    else:
        trajectory = net.propagate(x,env,area,stops,step,start=t)
    try:
        for stop, y in zip(stops,trajectory):
            if stop in times:
                h = times[stop]
                err = y[:3].numpy()-track[labels[int(h)],1:4]
                result[h] = dict(status="ok",days=stop/DAY,km=np.linalg.norm(err)/1000,
                                 position_m=y[:3].tolist(),area=area.item())
            atomic(prog,dict(result=result,t=stop,x=y.tolist()))
    except ArithmeticError:
        for h in labels:
            if result[str(h)]["status"] != "ok":
                result[str(h)] = dict(status="integration_failed")
    atomic(path,result)


def fingerprint(files):
    digest = hashlib.sha256()
    for f in files:
        digest.update(f.name.encode())
        digest.update(f.read_bytes())
    return digest.hexdigest()


def run(args, clean=CLEAN, root=Path("results")):
    torch.manual_seed(args.seed)
    index = json.loads((clean/"index.json").read_text())
    weather = {int(k):v for k,v in json.loads((clean/"weather.json").read_text()).items()}
    selected = {}
    for cloud in DATES:
        ids = sorted((k for k,v in index.items() if v == cloud),
                     key=lambda k:hashlib.sha256(k.encode()).digest())
        if not ids:
            raise ValueError(f"missing cloud {cloud}")
        selected.update({k:cloud for k in ids[:args.limit or None]})
    train = [k for k in selected if selected[k] not in FOLDS[args.fold]]
    test = [k for k in selected if selected[k] in FOLDS[args.fold]]
    data_hash = fingerprint([clean/"weather.json",clean/"index.json"]+
                            [clean/f"{k}.npy" for k in selected])
    config = dict(vars(args),data_hash=data_hash,code=fingerprint(sorted(Path(__file__).parent.glob("*.py"))),
                  train=train,test=test)
    out = root/args.tag/args.fold/f"seed{args.seed}"/args.model
    out.mkdir(parents=True,exist_ok=True)
    manifest = out/"manifest.json"
    if manifest.exists() and json.loads(manifest.read_text()) != config:
        raise ValueError("data, code or settings changed. Choose a fresh --tag")
    atomic(manifest,config)
    net = Hybrid(args.model,FORCES-set(args.disable),args.reference)
    opt = torch.optim.Adam(net.parameters(),lr=.001)
    ck = out/"checkpoint.pt"
    cursor, updates = 0, 0
    if ck.exists():
        cp = torch.load(ck,weights_only=True)
        net.load_state_dict(cp["model"])
        opt.load_state_dict(cp["optimizer"])
        cursor, updates = cp["cursor"],cp["updates"]
    def load(key):
        return np.load(clean/f"{key}.npy")
    if args.model != "fixed":
        for epoch in range(args.epochs):
            rng = np.random.default_rng(args.seed+epoch)
            for pos,key in enumerate(rng.permutation(train)):
                number = epoch*len(train)+pos
                if number < cursor:
                    continue
                track = load(key)
                info = prefix(track)
                stats = dict(key=str(key),epoch=epoch,loss=[],failed=0)
                if info is not None:
                    i, features = info
                    choices = list(arcs(track,i,12 if epoch==0 else 24))
                    for j in choices[:args.arcs]:
                        try:
                            loss = fit_one(net,opt,track,j,features,weather,args.step)
                        except ArithmeticError:
                            stats["failed"] += 1
                            continue
                        stats["loss"].append(loss)
                        updates += 1
                atomic(out/f"train-{number}.json",stats)
                tmp = ck.with_suffix(".tmp")
                torch.save(dict(model=net.state_dict(),optimizer=opt.state_dict(),
                                cursor=number+1,updates=updates),tmp)
                tmp.replace(ck)
                print(number+1,stats,flush=True)
        if not updates:
            raise ValueError("No usable training arcs. Check prefix, cadence and altitude.")
    net.eval()
    for mode in args.weather:
        dest = out/mode
        dest.mkdir(exist_ok=True)
        for key in test:
            forecast(net,load(key),weather,mode,args.step,dest/f"{key}.json",fast=args.fast)
            print(mode,key,"saved",flush=True)
    atomic(out/"complete.json",dict(updates=updates))


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("--tag",default="pilot")
    p.add_argument("--fold",choices=FOLDS,default="cosmos1408")
    p.add_argument("--seed",type=int,default=0)
    p.add_argument("--limit",type=int,default=3,help="per cloud, 0 for all")
    p.add_argument("--model",choices=["fixed","density","encoder","joint"],required=True)
    p.add_argument("--step",type=float,default=60.)
    p.add_argument("--reference",type=float,default=.02)
    p.add_argument("--disable",choices=sorted(FORCES),nargs="*",default=[])
    p.add_argument("--weather",choices=["observed","persistence"],nargs="+",default=["persistence"])
    p.add_argument("--epochs",type=int,default=2)
    p.add_argument("--arcs",type=int,default=2)
    p.add_argument("--fast",action="store_true",help="Use optional Numba CPU RK4 for evaluation")
    return p


if __name__ == "__main__":
    args = parser().parse_args()
    if min(args.step,args.epochs,args.arcs,args.reference)<=0 or min(args.limit,args.seed)<0:
        raise ValueError("invalid settings")
    run(args)

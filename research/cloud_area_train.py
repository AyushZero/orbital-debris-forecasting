"""Encoder-only ablation. Five seeds per held-out family, frozen MSIS."""
import json
from collections import defaultdict
import numpy as np
import torch
from research.cloud_area import BASE,OUT,Encoder,initial,penalty,prepare,prior
from research.cloud_memory import event
from research.cloud_memory_train import SEEDS,WINDOWS,atomic
from research.cloud_density import Atmosphere,integrate,decode
from research.cloud_panel import save_csv


class ContextOnly(Encoder):
    """Ablation retaining the same trend, context and initialization."""
    def forward(self,tokens,mask,ctx,raw):
        return super().forward(tokens,torch.zeros_like(mask),ctx,raw)


def fit(seed,env,s,index,x,samples,cells,target,context_only=False):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = ContextOnly() if context_only else Encoder()
    opt = torch.optim.AdamW(net.parameters(),lr=.008)
    pos = decode(target)[0]
    for _ in range(48):
        b = np.concatenate([rng.choice(a,12) for a in cells.values()])
        k = samples[b,0].long()
        d = samples[b,1]
        area = net(*(v[k] for v in x))
        q,ok = integrate(s[k],d,env,tuple(v[k] for v in index),area=area,steps=12)
        err = (decode(q)[0]-pos[b]).norm(dim=1)
        rate = (q[:,5]/target[b,5]-1)/(1e-6*(1+d))
        loss = (torch.where(ok,err,err.new_tensor(20000.)).log1p()
                +.2*torch.log1p(rate.square())+.05*penalty(area)).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    return {k:v.tolist() for k,v in net.state_dict().items()}


def run(context_only=False):
    OUT.mkdir(exist_ok=True)
    torch.set_num_threads(1)
    env = Atmosphere()
    rows = json.loads((BASE/"original.json").read_text())
    sync = json.loads((BASE/"sync.json").read_text())
    s,index,x = prepare(rows,env)
    assert all(v.isfinite().all() for v in x)
    checks = []
    for i,r in enumerate(rows):
        excluded = sum(l[9:14]!=r["history"][-1][0][9:14] or float(b[52:63])<=6.5
                       for l,b in r["history"][:-1])
        if excluded or not x[1][i].any():
            checks.append(dict(id=r["id"],excluded=excluded,used=int(x[1][i].sum())))
    save_csv(OUT/"prefix_audit.csv",checks)
    save_csv(OUT/"prior.csv",[dict(lo=l,hi=h,**dict(zip(("p05","median","p95"),prior(l,h)[0])))
                             for l,h in [(.11,2.),(.11,1.),(.2,2.),(.3,2.)]])
    for fold in ("fengyun","both2009","cosmos1408"):
        cells = defaultdict(list)
        ids,samples,pairs = set(),[],[]
        for i,r in enumerate(rows):
            if event(r["cloud"])==fold:
                continue
            for h,(t,pair) in r["targets"].items():
                ids.add(r["id"])
                cells[event(r["cloud"]),int(h)].append(len(samples))
                samples.append([i,(t-r["times"][-1])/86400])
                pairs.append(pair)
        assert len(cells)==2*len(WINDOWS)
        assert ids.isdisjoint(r["id"] for r in rows+sync if event(r["cloud"])==fold)
        target = initial(pairs)
        nets = [fit(seed,env,s,index,x,s.new_tensor(samples),cells,target,context_only) for seed in SEEDS]
        suffix = "_context" if context_only else ""
        atomic(OUT/f"{fold}{suffix}.json",dict(ids=sorted(ids),nets=nets))
        print(fold,len(ids),flush=True)


def restore(fold,keys,context_only=False):
    suffix = "_context" if context_only else ""
    fit = json.loads((OUT/f"{fold}{suffix}.json").read_text())
    assert set(fit["ids"]).isdisjoint(keys)
    for state in fit["nets"]:
        net = ContextOnly() if context_only else Encoder()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        yield net.eval()


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--context-only",action="store_true")
    run(parser.parse_args().context_only)

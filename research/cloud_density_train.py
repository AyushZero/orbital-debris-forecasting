"""Five-seed event-excluded fixed-A/m shared-density experiment."""
import json
from collections import defaultdict
import numpy as np
import torch
from research.cloud_memory import event
from research.cloud_memory_train import BASE,WINDOWS,SEEDS,atomic
from research.cloud_density import OUT,Atmosphere,Density,initial,integrate,decode


class ConstantDensity(Density):
    """A global log multiplier with identical optimizer and output bounds."""
    def forward(self,h,drivers):
        return 2*self.net(h.new_zeros((1,4))).flatten().tanh().expand_as(h)


def fit(records,env,seed,network=Density):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = network()
    opt = torch.optim.AdamW(net.parameters(),lr=.012)
    s = initial([r["history"][-1] for r in records])
    j,f = env.index(records)
    samples = []
    cells = defaultdict(list)
    for k,r in enumerate(records):
        for h,(t,pair) in r["targets"].items():
            cells[event(r["cloud"]),int(h)].append(len(samples))
            samples.append((k,(t-r["times"][-1])/86400,pair))
    assert len(cells)==2*len(WINDOWS)
    ids,d,pairs = zip(*samples)
    ids = torch.tensor(ids)
    d = s.new_tensor(d)
    target = initial(pairs)
    pos = decode(target)[0]
    for _ in range(48):
        # Equal weight per event and horizon, no tuning on held-out clouds.
        b = np.concatenate([rng.choice(a,12) for a in cells.values()])
        k = ids[b]
        q,ok = integrate(s[k],d[b],env,(j[k],f[k]),net,steps=12)
        err = (decode(q)[0]-pos[b]).norm(dim=1)
        # Rate term helps for endpoints with ambiguous revolution counts.
        rate = (q[:,5]/target[b,5]-1)/(1.e-6*(1+d[b]))
        correction = net((s[k,6]*(1-s[k,2])-1)*6378.135,env.drv[j[k]])
        loss = (torch.where(ok,err,err.new_tensor(20000.)).log1p()
                +.2*torch.log1p(rate.square())+.05*correction.square()).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    return {k:v.tolist() for k,v in net.state_dict().items()}


def run(constant=False):
    torch.set_num_threads(1)
    env = Atmosphere()
    rows = json.loads((BASE/"original.json").read_text())
    sync = json.loads((BASE/"sync.json").read_text())
    for fold in ("fengyun","both2009","cosmos1408"):
        train = [r for r in rows if event(r["cloud"])!=fold and r["targets"]]
        ids = {r["id"] for r in train}
        assert ids.isdisjoint(r["id"] for r in rows+sync if event(r["cloud"])==fold)
        network = ConstantDensity if constant else Density
        nets = [fit(train,env,seed,network) for seed in SEEDS]
        suffix = "_constant" if constant else ""
        atomic(OUT/f"{fold}{suffix}.json",dict(ids=sorted(ids),nets=nets))
        print(fold,len(ids),flush=True)


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--constant",action="store_true")
    run(parser.parse_args().constant)

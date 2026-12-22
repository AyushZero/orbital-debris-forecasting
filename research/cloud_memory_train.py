"""Fixed-budget event cross-fitting. Equal event and nominal horizon weights."""
import json
from collections import Counter
import numpy as np
import torch
from research.cloud_panel import OUT as BASE, WINDOWS, atomic
from research.cloud_memory import inputs, Memory, moments, event, initial, coefficients

OUT = BASE.parent/"cloud-memory-v1"
SEEDS = range(5)
MODES = ("static","shared","adaptive")


def training_data(records):
    s,x,a = inputs(records)
    samples = [(j,int(h),t,pair) for j,r in enumerate(records)
               for h,(t,pair) in r["targets"].items()]
    idx,h,t,pairs = zip(*samples)
    idx = np.array(idx)
    q = initial(pairs)
    d = s.new_tensor([(t-r["times"][-1])/86400 for (_,_,t,_),r in
                      zip(samples,(records[j] for j in idx))])
    md,wd,*_ = coefficients(s)
    # Mean argument of latitude avoids circular-orbit pericentre singularity.
    residual = q[:,3]+q[:,4]-s[idx,3]-s[idx,4]-(md[idx]+wd[idx])*1440*d
    change = q[:,5]/s[idx,5]-1
    cells = [(event(records[j]["cloud"]),day) for j,day in zip(idx,h)]
    counts = Counter(cells)
    assert len(counts)==2*len(WINDOWS)
    weight = s.new_tensor([1/(len(counts)*counts[c]) for c in cells])
    mu,sd = x.mean(0),x.std(0).clamp_min(.0001)
    return (mu,sd),(((x-mu)/sd).clamp(-4,4),a,torch.tensor(idx),d,
                    s[idx,5]*1440,residual,change,weight)


def objective(params,idx,d,n,residual,change,weight):
    loss,phase = moments(params[idx],d)
    angle = 3*n*phase-residual
    # Smooth periodic chord loss plus rate supervision to distinguish phase aliases.
    chord = (2*torch.sin(angle/2)).square()
    scale = 1e-5*(1+d)
    position = .5*torch.log1p(chord/scale.square())
    rate = .5*torch.log1p(((3*loss-change)/(1e-6*(1+d))).square())
    return ((position+.35*rate)*weight).sum()


def run():
    OUT.mkdir(exist_ok=True)
    torch.set_num_threads(1)
    rows = json.loads((BASE/"original.json").read_text())
    sync = json.loads((BASE/"sync.json").read_text())
    for fold in ("fengyun","both2009","cosmos1408"):
        train = [r for r in rows if event(r["cloud"])!=fold and r["targets"]]
        ids = {r["id"] for r in train}
        assert not ids.intersection(r["id"] for r in rows+sync if event(r["cloud"])==fold)
        (mu,sd),(x,a,*targets) = training_data(train)
        saved = dict(mu=mu.tolist(),sd=sd.tolist(),ids=sorted(ids),nets={})
        for mode in MODES:
            fits = []
            for seed in SEEDS:
                torch.manual_seed(seed)
                net = Memory(mode)
                opt = torch.optim.AdamW(net.parameters(),lr=.015)
                for step in range(50):
                    opt.zero_grad()
                    loss = objective(net(x,a),*targets)
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
                    opt.step()
                fits.append({k:v.tolist() for k,v in net.state_dict().items()})
            saved["nets"][mode] = fits
            print(fold,mode,len(ids),flush=True)
        atomic(OUT/f"{fold}.json",saved)


if __name__=="__main__":
    run()

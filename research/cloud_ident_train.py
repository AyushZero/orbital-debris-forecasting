"""Factorial circular terms and scale controls. Reuse the winding schedule."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from research.cloud_winding_train import (attach,dataset,Joint,R,event,SEEDS,atomic,FOLDS,
    WINDOWS,integrate,decode,penalty,cloud_loss,angular_moments,circular_loss,winding_loss,
    OUT as SOURCE)
from research.cloud_joint import SharedDensity

OUT = SOURCE.parent/"cloud-ident-v1"
VARIANTS = ("individual","harmonic","fixedrho","fixedarea","anchored")


class Anchored(SharedDensity):
    """Define log correction relative to one fixed atmosphere and altitude."""
    def forward(self,h,drivers):
        origin = super().forward(h.new_tensor([500.]),drivers.new_tensor([[120.,120.,np.expm1(2.)]]))
        return super().forward(h,drivers)-origin


class FixedArea(Joint):
    def forward(self,*x):
        _,tau,start = super().forward(*x)
        return x[3],tau,start


def model(variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    net = FixedArea() if variant=="fixedarea" else Joint()
    if variant=="anchored":
        with torch.random.fork_rng(devices=[]):
            density = Anchored()
        density.load_state_dict(net.density.state_dict())
        net.density = density
    if variant=="fixedrho":
        # The zero-initialized last layer makes the multiplier identically one.
        net.density.requires_grad_(False)
    return net


def fit(seed,blocks,s,index,x,env,variant):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = model(variant)
    opt = torch.optim.AdamW(net.parameters(),lr=.007)
    size = 10
    for step in range(48):
        chosen = [rng.integers(len(b[0]),size=size) for b in blocks]
        def batch(col):
            return np.concatenate([b[col][v] for b,v in zip(blocks,chosen)])
        k = batch(0)
        d,y,aux = [s.new_tensor(batch(i)) for i in (1,2,3)]
        # Keep the endpoint readout identical to the reference training run.
        # Auxiliary trajectories start at the same issue state, never reset.
        which = 1+step%2
        interior = aux[:,which,0]<aux[:,0,0]
        n = len(k)
        order = torch.cat((torch.arange(n),torch.arange(n),torch.where(interior)[0]))
        labels = torch.cat((aux[:,0],aux[interior,which]))
        dt = torch.cat((d,labels[:,0]))
        ix = tuple(v[k] for v in index)
        area,tau,start = net(*(v[k] for v in x))
        states,valid = integrate(s[k][order],dt,env,tuple(v[order] for v in ix),net.density,
            steps=12,area=area[order],tau=tau[order],initial_drag=start[order])
        p,v,ok = decode(states[:n])
        q = y[:,:3]
        error = torch.where(ok&valid[:n],(p-q).norm(dim=1),p.new_tensor(20000.))
        velocity = ((v-y[:,3:]).norm(dim=1)*500).log1p()
        radius = (p.norm(dim=1)-q.norm(dim=1)).abs().log1p()
        correction = net.density(R*(s[k,6]*(1-s[k,2])-1),env.drv[ix[0]])
        reg = .025*penalty(area)+.1*correction.square()+.05*(area/x[3][k]).log().square()
        def synced(t):
            return t[n//2:].reshape(-1,size,3)
        cloud = cloud_loss(synced(p),synced(q))
        # Keep matched trajectory baselines and counts but never learn extra
        # phase or rate targets from arcs with conflicting launch metadata.
        trusted = labels[:,4].bool()
        phase_state = states[n:][trusted]
        phase_targets = labels[trusted,:4]
        rate,turn = winding_loss(phase_state,phase_targets)
        loss = (error.log1p()+.15*velocity+.25*radius+reg).mean()+.2*cloud+.5*rate+.5*turn
        if variant!="harmonic":
            loss = loss+.3*circular_loss(phase_state,phase_targets)
        if variant!="individual":
            delta = angular_moments(synced(p),synced(v))-angular_moments(synced(q),synced(y[:,3:]))
            loss = loss+.2*delta.square().sum(1).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    return {k:v.tolist() for k,v in net.state_dict().items()}


def worker(fold):
    torch.set_num_threads(1)
    rows,blocks,s,index,x,env = dataset()
    blocks = attach(rows,blocks,fold)
    ids = sorted({rows[i]["id"] for b in blocks for i in b[0]})
    assert len(blocks)==4*len(WINDOWS)
    for variant in VARIANTS:
        nets = [fit(seed,blocks,s,index,x,env,variant) for seed in SEEDS]
        atomic(OUT/f"{fold}_{variant}.json",dict(ids=ids,nets=nets))
        print(fold,variant,len(ids),flush=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(worker,FOLDS))

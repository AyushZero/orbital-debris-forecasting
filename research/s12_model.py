"""S12 encoder and branch-local derivatives through 60 second RK4."""
from pathlib import Path
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from numba import njit
from research.s12_data import ROOT, DATA, o
from research.compiled_orbit import rate, integrate
from research.area2_fit import tensors

SCALE = np.array([1000.,20.,.04])
MASKS = {"joint":(1,1,1),"state":(1,1,0),"area":(0,0,1)}
EPS = 1e-20
# The density network is disabled, as in the S10 coupled solver.
FIXED = (False,np.zeros((16,4)),np.zeros(16),np.zeros(16),0.)


class Encoder(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.phi = nn.Sequential(nn.Linear(7,16),nn.Tanh(),nn.Linear(16,12),nn.Tanh())
        self.head = nn.Sequential(nn.Linear(25,16),nn.Tanh(),nn.Linear(16,3),nn.Tanh())
        nn.init.zeros_(self.head[2].weight)
        nn.init.zeros_(self.head[2].bias)
        self.register_buffer("active",torch.tensor(MASKS[arm],dtype=torch.double))
        self.double()

    def forward(self, seq, context, mask):
        pool = (self.phi(seq)*mask).sum(1)/mask.sum(1)
        return self.head(torch.cat((pool,context),1))*self.active


def dataset():
    rows = o.load(DATA/"split.csv")
    data = [o.read(DATA/(r["id"]+".json")) for r in rows]
    train = [i for i,r in enumerate(rows) if r["split"]=="train"]
    for r,d in zip(rows,data):
        assert all(r[k]==d[k] for k in r)
    inputs, norm = tensors(data,train)
    return data,inputs,norm


@lru_cache(None)
def environment(k):
    with np.load(DATA/(k+".npz")) as env:
        return (*[env[f"arr_{i}"] for i in range(4)],env["arr_4"].item())


@njit(cache=True)
def step(t,y,h,area,env,weights,feat):
    a = rate(t,y,area,0j,env,weights,feat)
    b = rate(t+h/2,y+h*a/2,area,0j,env,weights,feat)
    c = rate(t+h/2,y+h*b/2,area,0j,env,weights,feat)
    d = rate(t+h,y+h*c,area,0j,env,weights,feat)
    return y+h/6*(a+2*b+2*c+d)


@njit(cache=True)
def valid(y):
    r = y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))
    return o.R+120000 < r.real <= o.R+2100000


@njit(cache=True)
def solve(y, times, area, env, weights):
    # Read partial steps without changing the grid for a later forecast.
    out = np.full((len(times),6),np.nan+0j)
    t = 0.
    feat = np.zeros(4)
    for i,end in enumerate(times):
        while t+60 <= end:
            y = step(t,y,60.,area,env,weights,feat)
            if not valid(y):
                return out
            t += 60
        z = step(t,y,end-t,area,env,weights,feat) if end>t else y
        if valid(z):
            out[i] = z
    return out


def physical(base,u):
    params = base+u*SCALE
    params[2] = np.clip(params[2],.002,.2)
    return params


def rollout(r,params,horizons,columns=()):
    start = np.array(r["origin"])
    y = o.elements(torch.tensor(start[1:])).numpy()
    times = np.array([r["targets"][str(h)][0]-start[0] for h in horizons])
    assert np.all(np.diff(np.r_[0.,times])>0) and times[-1]<=8*o.DAY
    radius = np.linalg.norm(start[1:4])
    jac = np.zeros((len(times),3,3))
    for j in columns or (None,):
        p = params.astype(complex)
        if j is not None:
            p[j] += 1j*EPS
        z = y.astype(complex)
        z[5] += p[0]/radius
        z[0] += p[1]
        states = solve(z,times,p[2],environment(r["id"]),FIXED)
        xyz = np.stack([o.cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])/1000
        if j is not None:
            jac[:,:,j] = xyz.imag/EPS
    return xyz.real.copy(),jac


def loss_one(r,u,arm):
    hs = [h for h in (1,3) if str(h) in r["targets"]]
    base = torch.tensor(r["base"],dtype=torch.double)
    raw = base+u*torch.from_numpy(SCALE)
    params = torch.cat((raw[:2],raw[2:].clamp(.002,.2)))
    pos,J = rollout(r,params.detach().numpy(),hs,tuple(i for i,b in enumerate(MASKS[arm]) if b))
    target = np.array([r["targets"][str(h)][1:4] for h in hs])/1000
    ok = np.isfinite(pos).all(1)
    # Local linear representation preserves the exact forward value and its VJP.
    error = torch.from_numpy((pos-target)[ok]) + torch.from_numpy(J[ok])@(params-params.detach())
    failed = int(sum(~ok))
    cost = torch.log1p(error.square().sum(1)).sum()+failed*np.log1p(o.g.FAIL_KM**2)
    return cost/len(hs)+.01*u.square().sum(),failed


def main():
    dest = ROOT/"check"
    dest.mkdir(exist_ok=True)
    files = [DATA/"inputs.json",DATA/"complete.json"]
    for p in files:
        o.g.verify(p)
    o.receipt(dest/"inputs.json",files+[Path(__file__),Path("research/area2_fit.py")])
    data,_,_ = dataset()
    r = next(d for d in data if d["split"]=="train" and {"1","3"}<=d["targets"].keys())
    p = np.array([200.,-5.,.08])
    pos,J = rollout(r,p,[1,3],(0,1,2))
    start = np.array(r["origin"])
    y = o.elements(torch.tensor(start[1:])).numpy()
    y[5] += p[0]/np.linalg.norm(start[1:4])
    y[0] += p[1]
    def reference(params):
        z = y.copy()
        z[5] += (params[0]-p[0])/np.linalg.norm(start[1:4])
        z[0] += params[1]-p[1]
        return np.stack([o.cartesian(torch.from_numpy(integrate(z,0.,r["targets"][h][0]-start[0],
                         60.,params[2],environment(r["id"]),FIXED,False)[0])).numpy()[:3]/1000
                         for h in ("1","3")])
    diff = np.max(np.linalg.norm(pos-reference(p),axis=1))*1000
    rel = []
    for j,d in enumerate(np.diag([5.,.1,.0001])):
        fd = (reference(p+d)-reference(p-d))/(2*d[j])
        rel.append(np.linalg.norm(fd-J[:,:,j])/np.linalg.norm(fd))
    np.testing.assert_allclose(pos[1],rollout(r,p,[3])[0][0],atol=1e-9,rtol=0)
    test = dict(id=r["id"],relative=rel,position_m=diff)
    print(test)
    assert max(rel)<.005 and diff<.001
    o.atomic(dest/"gradient.json",test)
    o.receipt(dest/"complete.json",[dest/"inputs.json",dest/"gradient.json"])


if __name__=="__main__":
    main()

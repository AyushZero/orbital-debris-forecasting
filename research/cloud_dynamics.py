"""Experimental near-Earth controls. TEME km, time in days at the interface.

Secular coefficients and short-period map from native_elements (Vallado et al.,
AIAA 2006-6753). Re-evaluating secular rates is an experiment, not SGP4.
"""
import json
import numpy as np
import torch
from research.native_elements import R, K, initial, coefficients, mean, decode
from research.native_transfer import features, controls, propagate, ROOT
from research.native_msis import ROOT as MSIS, scale_height, solve
from research.cloud_panel import OUT


def secular(s, days, steps, *, rk4=True):
    """Integrate in log(a), e and unwrapped angles, no GP resets.

    At t=0, a=a0*(1-C*t)^2 gives d log(a)/dt=-2*C. Use the local
    coefficient at each stage, with the linear eccentricity loss A.
    Recompute the J2/J4 rates as n and p change. Omit oscillatory exchange.
    Stop using a trajectory once mean perigee falls below 100 km.
    """
    i,node,e,arg,m,n,a,b = s.T
    dt = days[:,None]*1440/steps
    y = torch.stack((node,e,arg,m,a.log()),1)
    ok = torch.ones_like(days,dtype=torch.bool)

    def unpack(z):
        O,E,w,M,L = z.T
        axis = L.exp()
        valid = (axis*(1-E)>1+100/R)&(E<1)&(E>=0)&torch.isfinite(z).all(1)
        q = torch.stack((i,O,E,w,M,K/axis**1.5,axis,b),1)
        return torch.where(valid[:,None],q,s),valid

    def rhs(z):
        q,valid = unpack(z)
        md,wd,od,_,_,_,_,C,A,*_ = coefficients(q)
        return torch.stack((od,-A,wd,md,-2*C),1),valid

    for _ in range(steps):
        f,v = rhs(y)
        g,w = rhs(y+dt*f/2)
        ok &= v&w
        if rk4:
            h,v = rhs(y+dt*g/2)
            j,w = rhs(y+dt*h)
            ok &= v&w
            g = (f+2*g+2*h+j)/6
        y = torch.where(ok[:,None],y+dt*g,y)
    q,v = unpack(y)
    p,u,good = decode(q)
    return p,u,good&v&ok


def prepare(records):
    histories = [r["history"] for r in records]
    s = initial([h[-1] for h in histories])
    smooth = s.clone()
    # Robust control using all prefix B* values, with no target information.
    smooth[:,7] = s.new_tensor([np.median([float(l[53:59])*10**(int(l[59:61])-5)
                                           for l,_ in h]) for h in histories])
    nets = {}
    settings = json.loads((MSIS/"settings.json").read_text())
    for cloud,fold in [("fengyun","combined"),("iridium","Collision"),
                       ("cosmos2251","Collision"),("cosmos1408","Cosmos1408")]:
        # The legacy driver rejects Jan 1. Never silently impute these inputs.
        idx = [j for j,r in enumerate(records) if r["cloud"]==cloud
               and float(histories[j][-1][0][20:32])>=2]
        if not idx:
            continue
        if cloud=="fengyun":
            clean = json.loads((OUT/"fengyun_fold.json").read_text())
            fit = clean["fit"]
            settings[fold] = clean["settings"]
            assert set(records[j]["id"] for j in idx).isdisjoint(
                clean["train_ids"]+clean["validation_ids"])
        else:
            fit = json.loads((ROOT/f"{fold}.json").read_text())
        x,q = features([histories[j] for j in idx])
        X,u = controls(x,fit)
        H = scale_height([histories[j][-1] for j in idx],q)
        assert torch.isfinite(X).all() and torch.isfinite(u).all()
        nets[cloud] = (np.array(idx),X,u,H,fit["mode"],settings[fold])
    # Causal cross-check of signed B* using the observed mean motion trend.
    # For dn/dt=3*n*C, infer C from separated prefix pairs. Limit its
    # influence to 25% of the epoch coefficient and suppress negative drag.
    constrained = s.clone()
    unit = s.clone()
    unit[:,7] = 1
    response = (3*s[:,5]*coefficients(unit)[7]*1440).numpy()
    for j,r in enumerate(records):
        age = (r["times"][-1]-np.array(r["times"]))/86400
        n = np.array([float(l[52:63]) for _,l in r["history"]])*2*np.pi/1440
        mask = age>=3
        trend = np.median((n[-1]-n[mask])/age[mask])/response[j]
        b = s[j,7].item()
        constrained[j,7] = max(0.,b+.25*np.clip(trend-b,-abs(b),abs(b)))
    return s,smooth,nets,constrained


def predict(inputs, index, days):
    state,robust,nets,constrained = inputs
    s = state[index]
    d = s.new_tensor(days)
    for name,q in (("analytic",s),("median_star",robust[index]),("trend",constrained[index])):
        yield name,decode(mean(q,d,coefficients(q)))
    steps = max(1,int(np.ceil(max(days))))
    yield "midpoint",secular(s,d,steps,rk4=False)
    coarse = secular(s,d,steps)
    fine = secular(s,d,2*steps)
    yield "secular",coarse
    yield "secular_half",fine
    yield "checked",refine(s,d,steps,coarse,fine)
    yield "robust_secular",secular(robust[index],d,steps)
    for name in ("transfer","transfer_refined","msis"):
        pos = s.new_full((len(s),3),float("nan"))
        vel = pos.clone()
        valid = torch.zeros(len(s),dtype=torch.bool)
        for ids,X,u,H,mode,params in nets.values():
            _,j,k = np.intersect1d(index,ids,return_indices=True)
            if not len(j):
                continue
            args = s[j],d[j],X[k],u[k],mode
            if name.startswith("transfer"):
                _,p,v,ok = propagate(*args,steps=8 if name=="transfer" else max(32,2*steps))
            else:
                _,p,v,ok = solve(*args,H[k],params)
            pos[j],vel[j],valid[j] = p,v,ok
        yield name,(pos,vel,valid)


def refine(s,d,steps,coarse,fine,tolerance=.1):
    """Reject unsettled trajectories after four further RK4 step halvings."""
    p,v,ok = (z.clone() for z in fine)
    idx = torch.where((ok!=coarse[2]) | (ok & ((p-coarse[0]).norm(dim=1)>tolerance)))[0]
    for factor in (4,8,16,32):
        if not len(idx):
            break
        a,b,c = secular(s[idx],d[idx],steps*factor)
        retry = (c!=ok[idx]) | (c & ((a-p[idx]).norm(dim=1)>tolerance))
        p[idx],v[idx],ok[idx] = a,b,c
        idx = idx[retry]
    ok[idx] = False
    return p,v,ok

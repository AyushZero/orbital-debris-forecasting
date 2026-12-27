"""Five-seed leave-event-out training, restartable per fit."""
import sys,time,json
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
import numpy as np
import torch
from research.r3_data import ROOT,H,FOLDS,MODES
from research.cloud_phase import Companion
from research.cloud_density import integrate,decode,R
from research.cloud_winding_train import winding_loss,circular_loss
from research.cloud_area import penalty

def cache():
    torch.set_num_threads(1)
    return SimpleNamespace(**torch.load(ROOT/'cache.pt',weights_only=False))

def rollout(c,nets,mode,k,d,peer,steps):
    legacy=mode=='legacy'
    x=c.x if legacy else c.new
    inputs=[a[k] for a in x]
    params=torch.stack([torch.stack(m(*inputs)) for m in nets])
    a=params[:,0].log().mean(0).exp()
    t,b=params[:,1:].mean(0)
    if mode=='direct':a=inputs[3]
    shift=0.
    if mode=='peer':
        shift=.2*torch.stack([m.effect(peer[k]).flatten().tanh() for m in nets]).mean(0)
    def density(h,drv):
        return torch.stack([n.density(h,drv) for n in nets]).mean(0)+shift
    loc=c.loc[k]*(1 if legacy else 185)
    env=c.old if legacy else c.dynamic
    s=c.s[k]
    net=None if mode=='unit' else density
    z,live=integrate(s,d,env,(loc,c.f[k]),net,steps=steps,observed=not legacy,area=a,tau=t,initial_drag=b)
    corr=0 if net is None else density(R*(s[:,6]*(1-s[:,2])-1),env.drv[loc]).square()
    reg=.025*penalty(a)+.1*corr+.05*(a/inputs[3]).log().square()
    return z,live,reg

def position(z,valid,y):
    p,v,ok=decode(z)
    err=torch.where(ok&valid,(p-y[:,:3]).norm(dim=1),p.new_tensor(20000.))
    return err,(p.norm(dim=1)-y[:,:3].norm(dim=1)).abs(),(v-y[:,3:]).norm(dim=1)

def split(c,fold):
    train,valid=[],[]
    for k,d,y,aux,h in c.train[fold]:
        assert not (c.family[k]==fold).any()
        use=c.val[k]
        train.append((k[~use],d[~use],y[~use],aux[~use]))
        if h in H:
            # Deterministic validation subset per panel/event/horizon.
            v=np.where(use)[0][:96]
            valid.append((k[v],d[v],y[v]))
    assert all(len(v[0]) for v in valid+train)
    pools=[]
    for g in FOLDS:
        if g==fold:continue
        for status in [0,1]:
            ix=np.argwhere(((c.family==g)&~c.val)[:,None] & (c.status==status))
            if len(ix): pools.append(ix)
    return train,valid,pools

@torch.no_grad()
def validate(c,net,mode,valid):
    k,d,y=[np.concatenate(v) for v in zip(*valid)]
    z,ok,_=rollout(c,[net],mode,k,c.s.new_tensor(d),c.train_peer,24)
    err=position(z,ok,c.s.new_tensor(y))[0].log1p()
    return float(torch.stack([part.mean() for part in err.split([len(v[0]) for v in valid])]).mean())

def fit(c,fold,mode,seed):
    path=ROOT/f'{fold}_{mode}_{seed}.json'
    if path.exists():return
    tic=time.monotonic()
    train,valid,pools=split(c,fold)
    torch.manual_seed(seed)
    net=Companion()
    opt=torch.optim.AdamW(net.parameters(),lr=.007)
    rng=np.random.default_rng(seed)
    history=[]
    best=np.inf
    for u in range(1,49):
        parts=[rng.integers(len(b[0]),size=10) for b in train]
        k,d,y,aux=[np.concatenate([b[col][i] for b,i in zip(train,parts)]) for col in range(4)]
        m=len(k)
        interior=aux[:,1+u%2,0]<aux[:,0,0]
        label=np.concatenate((aux[:,0],aux[interior,1+u%2]))
        mask=label[:,4].astype(bool)
        ii=np.concatenate((k,k[interior]))[mask]
        targets=c.s.new_tensor(label[mask,:4])
        dec=np.concatenate([pool[rng.integers(len(pool),size=12)] for pool in pools])
        ix,h=dec.T
        assert not c.val[ix].any() and not (c.family[ix]==fold).any()
        dt=np.array(H)[h]+c.delta[ix]
        order=np.concatenate((k,ii,ix))
        days=c.s.new_tensor(np.concatenate((d,label[mask,0],dt)))
        z,live,reg=rollout(c,[net],mode,order,days,c.train_peer,12)
        err,r,v=position(z[:m],live[:m],c.s.new_tensor(y))
        states=z[m:m+len(ii)]
        rate,turn=winding_loss(states,targets)
        loss=(err.log1p()+.25*r.log1p()+.15*(v*500).log1p()+reg[:m]).mean()
        loss=loss+.5*(rate+turn)+.3*circular_loss(states,targets)
        if mode not in ('legacy','exposure'):
            end=z[-len(ix):]
            height=R*(end[:,6]*(1-end[:,2])-1)
            # Smooth boundary margin; capped height avoids extreme high-orbit leverage.
            loss=loss+.2*torch.nn.functional.binary_cross_entropy_with_logits(
                (120-height)/40,c.s.new_tensor(c.status[ix,h]))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
        if u in (12,24,48):
            score=validate(c,net,mode,valid)
            history.append([u,float(loss.detach()),score])
            if score<best:
                best=score
                chosen=u
                weights={k:v.tolist() for k,v in net.state_dict().items()}
    result=dict(fold=fold,mode=mode,seed=seed,history=history,chosen=chosen,weights=weights,
                seconds=round(time.monotonic()-tic,2))
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(result,allow_nan=False))
    temp.replace(path)
    print(path.name,chosen,result['seconds'],flush=True)

def worker(fold):
    c=cache()
    for seed in range(5):
        for mode in MODES:fit(c,fold,mode,seed)

if __name__=='__main__':
    if '--pilot' in sys.argv:fit(cache(),'cosmos1408','decay',0)
    else:
        with ProcessPoolExecutor(3) as pool:list(pool.map(worker,FOLDS))

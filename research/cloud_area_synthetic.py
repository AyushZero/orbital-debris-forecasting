"""Controlled NASA-distributed fragment clouds, no synthetic retraining.
These are synthetic mean-element observations, not TLE fits or actual breakups.
"""
import numpy as np
import torch
from scipy.stats import spearmanr
from research.cloud_area import OUT,length,mixture,features,MEDIAN,R
from research.cloud_area_train import restore
from research.cloud_density import Atmosphere,K,integrate,AREA
from research.cloud_panel import save_csv


def draw(rng,n):
    size = length(rng.random(n))
    w,m,s,p,t = mixture(size)
    branch = rng.random(n)<w
    return size,10**rng.normal(np.where(branch,m,p),np.where(branch,s,t))


def orbit(alt,n):
    s = torch.zeros((n,8),dtype=torch.double)
    s[:,0] = np.deg2rad(82)
    s[:,2] = .003
    s[:,6] = (1+alt/R)/(1-s[:,2])
    s[:,5] = K/s[:,6]**1.5
    return s


def anchor(env,j,factor):
    # A separate known-area reference with noise-free terminal mean motion.
    s = orbit(450,1)
    def final(scale):
        q,ok = integrate(s,s.new_tensor([14.]),env,(j[:1],s.new_zeros(1)),steps=28,area=AREA*scale)
        assert ok.all()
        return float(q[0,5])
    observed = final(factor)
    lo,hi = .2,3.
    for _ in range(32):
        mid = (lo+hi)/2
        if final(mid)<observed:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    env = Atmosphere()
    rng = np.random.default_rng(1905)
    n = 512
    models = list(restore("cosmos1408",[]))
    day = int(np.datetime64("2021-12-15","D").astype(int))
    j = torch.full((n,),int(np.where(env.days==day)[0][0]),dtype=torch.long)
    frac = torch.zeros(n,dtype=torch.double)
    results,individual = [],[]
    for factor in (.65,1.,1.6):
        estimated = anchor(env,j,factor)
        for alt in (450,650,850):
            # Paired draws across density factors and altitudes.
            rng = np.random.default_rng(1905)
            size,area = draw(rng,n)
            true = torch.from_numpy(area)
            s = orbit(alt,n)
            day_grid = np.arange(0,15,2)
            states = [s]
            ok = torch.ones(n,dtype=torch.bool)
            for day_offset in day_grid[1:]:
                q,valid = integrate(s,s.new_full((n,),float(day_offset)),env,(j,frac),
                                  steps=int(day_offset)*2,area=true*factor)
                states.append(q)
                ok &= valid
            # Exact non-identifiability: 2x density and half the area yield
            # the same product at every integration step.
            alternate,_ = integrate(s,s.new_full((n,),14.),env,(j,frac),steps=28,
                                    area=true/2,net=lambda h,drv: h.new_full(h.shape,np.log(2*factor)))
            torch.testing.assert_close(alternate,states[-1],rtol=1e-10,atol=1e-10)
            seq = torch.stack([a[:,5] for a in states],1)
            seq *= 1+torch.from_numpy(rng.normal(0,1e-6,seq.shape))
            end = states[-1].clone()
            end[:,5] = seq[:,-1]
            end[:,6] = (K/end[:,5])**(2/3)
            age = torch.from_numpy(14.-day_grid[:-1]).expand(n,-1)
            x = features(end,age,seq[:,:-1],env,(j,frac))
            learned = torch.stack([model(*x) for model in models]).log().mean(0).exp().numpy()
            keep = ok.numpy()
            direct = x[-1].numpy()
            for name,y in dict(prior=np.full(n,MEDIAN),direct=direct,encoder=learned,
                               anchored_direct=direct/estimated,anchored_encoder=learned/estimated).items():
                err = np.log10(y[keep]/area[keep])
                results.append(dict(factor=factor,alt=alt,model=name,total=n,valid=keep.sum(),
                    anchor_factor=estimated,median_ratio=10**np.median(err),
                    mad_dex=np.median(abs(err)),within_two=np.mean(abs(err)<=np.log10(2)),
                    rank=spearmanr(y[keep],area[keep]).statistic if name!="prior" else ""))
            for k in range(n):
                individual.append(dict(factor=factor,alt=alt,k=k,length=size[k],area=area[k],
                    valid=int(keep[k]),direct=direct[k],encoder=learned[k]))
    save_csv(OUT/"synthetic.csv",results)
    save_csv(OUT/"synthetic_individual.csv",individual)


if __name__=="__main__":
    run()

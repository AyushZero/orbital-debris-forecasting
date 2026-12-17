"""Compare actual trained network gradients to PyTorch on real arcs."""
import torch
import numpy as np
from pathlib import Path
from debris.run import CLEAN,prefix,arcs,context
from debris.model import Hybrid,R
from debris.environment import sample
from debris.prepare import atomic
from debris.report import read
from research.compiled_orbit import gradients


def compare(model,x,j,feat,env,step=60.):
    row,target=x[j:j+2]
    def flatten():
        return torch.cat([p.grad.ravel() for p in model.parameters() if p.grad is not None]).numpy()
    model.zero_grad()
    fast=gradients(model,row,target,feat,env,step)
    derived=flatten().copy()
    model.zero_grad()
    area,offset=model.area(feat)
    pred=next(model.propagate(torch.tensor(row[1:7]),env,area,[target[0]-row[0]],step))
    err=(pred[:3]-torch.tensor(target[1:4]))/1000
    f=sample(env,0,torch.tensor((np.linalg.norm(row[1:4])-R)/1000,dtype=torch.float64))[3]
    loss=torch.log1p(err.square().sum())+.01*(offset.square()+model.correction(f).square())
    loss.backward()
    ref=flatten()
    return dict(loss_diff=abs(fast-loss.item()),gradient_relative=float(np.linalg.norm(derived-ref)/np.linalg.norm(ref)))


def main():
    torch.set_num_threads(1)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    results=[]
    for k in ("52252","30050"):
        x=np.load(CLEAN/f"{k}.npy")
        i,feat=prefix(x)
        j=next(arcs(x,i,24))
        dt=x[j+1,0]-x[j,0]
        env=context(weather,x[j],dt,"observed")
        for kind in ("density","encoder","joint"):
            net=Hybrid(kind)
            net.load_state_dict(torch.load(Path("results/pilot/cosmos1408/seed0")/kind/"checkpoint.pt",
                                           weights_only=True)["model"])
            result=dict(model=kind,id=k,dt=dt,**compare(net,x,j,feat,env))
            print(result,flush=True)
            results.append(result)
            atomic(Path("results/adjoint-validation.json"),results)
            assert result["gradient_relative"]<1e-5 and result["loss_diff"]<1e-6


if __name__=="__main__":
    main()

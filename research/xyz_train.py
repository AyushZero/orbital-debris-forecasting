"""End-to-end Cartesian residual fit with numerical sensitivities through DOP853."""
import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from research.xyz_inventory import ROOT,PRIOR,OLD,lock,read,rank
from research.cartesian_ode import setup,xyz,torch,np,encode,enrich,FAIL
from research.full_train import digest
from pathlib import Path
from torch import nn

def model():
    net=nn.Sequential(nn.Linear(41,16),nn.Tanh(),nn.Linear(16,2),nn.Tanh()).double()
    nn.init.zeros_(net[2].weight)
    nn.init.zeros_(net[2].bias)
    return net


def propagate(args,r,output,factor=1.):
    rot,y,body,J,rho,params=args
    y=y.copy()
    # Map desired along-track drift to a Cartesian velocity perturbation via orbital energy.
    _,_,c,_,axis,speed=r["base"]
    dv=output[0]*(1+min(6,c))
    y[3:]*=1-dv/(3*speed)*(speed*1000/86400)**2/(y[3:]@y[3:])
    return xyz((rot,y,body,J,rho,params),r["days"],np.exp(.45*output[1])*factor)


def gradient(job):
    r,out=job
    args=setup(r)
    target=np.array(r["truth"])
    def loss(z):
        p=propagate(args,r,z)
        err=FAIL if p is None else np.linalg.norm(p-target)
        return np.log1p(err**2)+.025*err/r["days"]**1.5
    eps=1.e-4
    return [(loss(out+d)-loss(out-d))/(2*eps) for d in np.eye(2)*eps]


def data():
    rows=[enrich(r) for f in ("original","later","modern") for r in read(OLD/(f+".json")) if r["split"]=="train"]
    rows.extend(enrich(encode(r)) for r in read(PRIOR/"train.json") if r["p"] is not None)
    assert all(r["split"]=="train" for r in rows)
    return rows


def fit(limit,epochs,workers):
    torch.set_num_threads(1)
    torch.manual_seed(271)
    net=model()
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    rows=data()
    rng=np.random.default_rng(271)
    # The short pilot includes extra low-perigee examples. Full mode retains every row.
    if limit:
        low=[r for r in rows if r["x"][0]<-.62]
        high=[r for r in rows if r["x"][0]>=-.62]
        rows=[g[i] for g,n in ((low,limit//3),(high,limit-limit//3)) for i in rng.permutation(len(g))[:n]]
    x=torch.tensor([r["x"] for r in rows],dtype=torch.double)
    folder=ROOT/(f"pilot-{limit}" if limit else "full")
    folder.mkdir(exist_ok=True)
    lock(folder/"plan.json",dict(n=len(rows),source=digest(Path(__file__)),seed=271))
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        for epoch in range(epochs):
            order=rng.permutation(len(rows))
            for j in range(0,len(rows),32):
                idx=order[j:j+32]
                opt.zero_grad()
                out=net(x[idx])
                gradients=list(pool.map(gradient,[(rows[i],v) for i,v in zip(idx,out.detach().numpy())]))
                grad=torch.tensor(gradients,dtype=torch.double).clamp(-10,10)
                out.backward(grad/len(idx))
                nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
                opt.step()
                if j%256==0 or j+len(idx)==len(order):
                    print(epoch+1,j+len(idx),len(rows),round(time.monotonic()-start,1),flush=True)
            lock(folder/f"epoch-{epoch+1}.json",{k:v.tolist() for k,v in net.state_dict().items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit",type=int,default=320)
    parser.add_argument("--epochs",type=int,default=1)
    parser.add_argument("--workers",type=int,default=4)
    a=parser.parse_args()
    fit(a.limit,a.epochs,a.workers)

"""Five-seed joint training on other families' original and synchronized arcs."""
import json
import numpy as np
import torch
from research.cloud_joint import Joint,prepare_joint,R
from research.cloud_joint_env import BASE,OUT,Atmosphere,Climate
from research.cloud_memory_train import event,WINDOWS,SEEDS,atomic
from research.cloud_area import penalty
from research.cloud_density import integrate,decode


def dataset():
    env = Atmosphere()
    rows,blocks = [],[]
    for panel in ("original","sync"):
        group = json.loads((BASE/f"{panel}.json").read_text())
        for h in WINDOWS:
            k = np.array([i for i,r in enumerate(group) if str(h) in r["targets"]])
            with np.load(BASE/f"{panel}_{h}d.npz") as data:
                assert data["ids"].tolist()==[group[i]["id"] for i in k]
                dt = (data["times"]-np.array([group[i]["times"][-1] for i in k]))/86400
                for fold in ("fengyun","both2009","cosmos1408"):
                    take = np.array([event(group[i]["cloud"])==fold for i in k])
                    blocks.append((fold,k[take]+len(rows),dt[take],data["reference"][take]))
        rows.extend(group)
    s,index,x = prepare_joint(rows,env)
    return rows,blocks,s,index,x,Climate(env)


def cloud_loss(p,q):
    # Each block is one event at one synchronized epoch. Cartesian marginals
    # use exact one-dimensional W1. Centroid and radius have separate scales.
    center = (p.mean(1)-q.mean(1)).norm(dim=1)
    spatial = (p.sort(dim=1).values-q.sort(dim=1).values).abs().mean((1,2))
    radial = (p.norm(dim=2).sort(dim=1).values-q.norm(dim=2).sort(dim=1).values).abs().mean(1)
    return (torch.log1p(center/100)+torch.log1p(spatial/100)+torch.log1p(radial)).mean()/3


def train(seed,blocks,s,index,x,env,*,cloud_weight=.2,peers=None,model=Joint):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = model()
    opt = torch.optim.AdamW(net.parameters(),lr=.007)
    size = 10
    for _ in range(48):
        sampled = [rng.integers(len(k),size=size) for _,k,_,_ in blocks]
        k = np.concatenate([b[1][ids] for b,ids in zip(blocks,sampled)])
        d = s.new_tensor(np.concatenate([b[2][ids] for b,ids in zip(blocks,sampled)]))
        y = s.new_tensor(np.concatenate([b[3][ids] for b,ids in zip(blocks,sampled)]))
        ix = tuple(v[k] for v in index)
        area,tau,start = net(*(v[k] for v in x))
        density = net.density if peers is None else net.condition(peers[k])
        z,valid = integrate(s[k],d,env,ix,density,steps=12,area=area,tau=tau,initial_drag=start)
        p,v,ok = decode(z)
        q = y[:,:3]
        dist = (p-q).norm(dim=1)
        error = torch.where(ok&valid,dist,dist.new_tensor(20000.))
        # Velocity and radius gradients remain available when phase has wrapped.
        velocity = ((v-y[:,3:]).norm(dim=1)*500).log1p()
        radius = (p.norm(dim=1)-q.norm(dim=1)).abs().log1p()
        correction = density(R*(s[k,6]*(1-s[k,2])-1),env.drv[ix[0]])
        reg = .025*penalty(area)+.1*correction.square()+.05*(area/x[3][k]).log().square()
        n = len(k)//2
        cloud = cloud_loss(p[n:].reshape(-1,size,3),q[n:].reshape(-1,size,3))
        loss = (error.log1p()+.15*velocity+.25*radius+reg).mean()+cloud_weight*cloud
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    return {k:v.tolist() for k,v in net.state_dict().items()}


def run():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    rows,blocks,s,index,x,env = dataset()
    for fold in ("fengyun","both2009","cosmos1408"):
        train_blocks = [b for b in blocks if b[0]!=fold]
        assert len(train_blocks)==4*len(WINDOWS)
        ids = sorted({rows[i]["id"] for _,k,_,_ in train_blocks for i in k})
        assert set(ids).isdisjoint(r["id"] for r in rows if event(r["cloud"])==fold)
        nets = [train(seed,train_blocks,s,index,x,env) for seed in SEEDS]
        atomic(OUT/f"{fold}.json",dict(ids=ids,nets=nets))
        print(fold,len(ids),flush=True)


if __name__=="__main__":
    run()

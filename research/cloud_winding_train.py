"""Fixed-budget event-excluded training. New losses only, unchanged joint dynamics."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import numpy as np
import torch
from research.cloud_phase import dataset,Joint,R,event,SEEDS,atomic,FOLDS
from research.cloud_winding_labels import OUT,TAU
from research.cloud_joint_train import WINDOWS,integrate,decode,penalty,cloud_loss

VARIANTS = ("winding","circular")


def winding_loss(z,labels):
    # Actual elapsed day, mean motion in rad/min, mean argument of latitude
    # (rad, possibly unresolved), wrapped angle. Smooth logarithmic errors.
    d,n,phase,_ = labels.T
    dn = (z[:,5]/n-1)/(1e-6*(1+d))
    usable = torch.isfinite(phase)
    turn = (z[:,3]+z[:,4]-phase.nan_to_num())/TAU
    scaled = turn/(1e-4+1e-5*d.square())
    motion = .5*torch.log1p(dn.square()).mean()
    cumulative = .5*torch.log1p(scaled[usable].square()).sum()/usable.sum().clamp_min(1)
    return motion,cumulative


def circular_loss(z,labels):
    # Smooth at the branch cut. Mean angles include perigee for nearly circular orbits.
    return (1-(z[:,3]+z[:,4]-labels[:,3]).cos()).mean()


def angular_moments(p,v):
    # True argument of latitude relative to each ascending node.
    normal = torch.nn.functional.normalize(torch.linalg.cross(p,v),dim=-1)
    node = torch.nn.functional.normalize(torch.stack(
        (-normal[...,1],normal[...,0],torch.zeros_like(normal[...,0])),-1),dim=-1)
    u = torch.atan2((p*torch.linalg.cross(normal,node)).sum(-1),(p*node).sum(-1))
    angles = u[...,None]*p.new_tensor([1,2,3])
    return torch.cat((angles.cos(),angles.sin()),-1).mean(1)


def attach(rows,blocks,fold):
    held = {r["id"] for r in rows if event(r["cloud"])==fold}
    labels = defaultdict(list)
    with (OUT/"labels.csv").open() as stream:
        for r in csv.DictReader(stream):
            if r["id"] in held:
                continue
            key = r["panel"],r["id"],int(r["h"])
            labels[key].append((float(r["days"]),float(r["motion"]),
                                float(r["phase"] or "nan"),float(r["angle"]),int(r["consistent"])))
    training = []
    for i,(family,k,d,y) in enumerate(blocks):
        if family==fold:
            continue
        panel = "original" if i<len(blocks)//2 else "sync"
        h = list(WINDOWS)[(i//len(FOLDS))%len(WINDOWS)]
        targets = []
        for j in k:
            r = rows[j]
            aux = labels[panel,r["id"],h]
            assert 1<=len(aux)<=3 and r["id"] not in held
            assert abs(aux[-1][0]-(r["targets"][str(h)][0]-r["times"][-1])/86400)<1e-8
            targets.append([aux[-1],aux[0],aux[-2] if len(aux)>1 else aux[-1]])
        training.append((k,d,y,np.asarray(targets)))
    return training


def fit(seed,blocks,s,index,x,env,variant):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = Joint()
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
        if variant=="circular":
            delta = angular_moments(synced(p),synced(v))-angular_moments(synced(q),synced(y[:,3:]))
            loss = loss+.3*circular_loss(phase_state,phase_targets)+.2*delta.square().sum(1).mean()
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
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(worker,FOLDS))

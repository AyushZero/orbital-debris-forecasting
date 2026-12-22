"""No-refit continuous controls, external scale and joint predictive draws."""
import csv,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from research.cloud_calibration import OUT,baseline
from research.cloud_ident_train import OUT as OLD,model,FOLDS,event
from research.cloud_phase_score import BASE,Atmosphere,Climate,prepare_joint,step_counts,restore
from research.cloud_density import R,integrate,decode
from research.cloud_joint_score import shared
from research.cloud_panel import save_csv

H = (30,90,180)
DRAWS = 25


def gate(s,x,env,j):
    hp = R*(s[:,6]*(1-s[:,2])-1)
    k = ((hp-100)/25).long().clamp(0,env.log.shape[1]-2)
    height = 25/(env.log[j,k]-env.log[j,k+1])
    ratio = 360*R*s[:,6]*x[5]/height
    return ratio.square()/(1+ratio.square())


def calibration(days):
    with (OUT/"daily.csv").open() as stream:
        series = list(csv.DictReader(stream))
    times = np.array([int(r["day"]) for r in series])
    logs = np.array([float(r["log_ratio"]) for r in series])
    values = {}
    for day in np.unique(days):
        now,scatter,n = baseline(times,logs,day,28)
        long,spread,m = baseline(times,logs,day,84)
        if n<3:
            now = long
        values[day] = now,long,scatter/np.sqrt(max(1,n)),spread,n,m
    return torch.tensor([values[d] for d in days],dtype=torch.double).T


def area_scatter(x):
    tokens,mask,_,raw,*_ = x
    a = torch.sinh(tokens[:,:,2]*4)*.02
    keep = mask & (tokens[:,:,0]*14>=3) & (a>0)
    # Overlapping historical arcs. Use dispersion, without treating them as independent.
    residual = (a/raw[:,None]).log().abs().masked_fill(~keep,torch.nan)
    return (1.4826*residual.nanmedian(1).values).nan_to_num().clamp(max=np.log(2))


def solve(s,d,env,ix,net,area,tau,start,steps):
    z,ok = integrate(s,d,env,ix,net,area=area,tau=tau,initial_drag=start,steps=steps)
    p,v,valid = decode(z)
    return torch.cat((p,v,(ok&valid&torch.isfinite(v).all(1))[:,None],z[:,5:6]),1).numpy()


def load(fold,ids):
    state = json.loads((OLD/f"{fold}_individual.json").read_text())
    assert set(ids).isdisjoint(state["ids"])
    nets = []
    for weights in state["nets"]:
        net = model("individual")
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in weights.items()})
        nets.append(net.eval())
    point = restore(fold,"point",ids)
    assert len(nets)==len(point)==5
    return nets,point


@torch.no_grad()
def run(task):
    panel,fold = task
    torch.set_num_threads(1)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    ids = [r["id"] for r in rows]
    env = Atmosphere()
    s,(j,f),x = prepare_joint(rows,env)
    env = Climate(env)
    nets,point = load(fold,ids)
    weight = gate(s,x,env,j)
    hp = R*(s[:,6]*(1-s[:,2])-1)
    def params(n):
        area,tau,start = n(*x)
        return torch.stack([area.log(),tau.log(),start,n.density(hp,env.drv[j])])
    controls = torch.stack([torch.lerp(params(a),params(b),weight) for a,b in zip(nets,point)])
    loga,logtau,initial,bias = controls.mean(0)
    days = env.days[j.numpy()]
    recent,long,measurement,spread,n,m = calibration(days)
    # Map inferred effective product onto an external density scale at issue.
    # Using the same offset for the future cancels exactly at issue.
    physical = loga+bias-recent
    rng = torch.Generator().manual_seed(818+FOLDS.index(fold))
    def noise(cols):
        return torch.randn(DRAWS,cols,dtype=s.dtype,generator=rng)
    pick = torch.arange(DRAWS)%5
    history = area_scatter(x)
    # Shared density errors per event, fragment-specific trend noise and
    # paired neural seeds. Same samples across horizons, no output conditioning.
    past = recent+measurement*noise(1)
    future = long+spread*noise(1)
    a,t,st,b = controls[pick].unbind(1)
    samples = a+b-past+history*noise(len(rows))
    drag = samples+future
    details = []
    def quant(mat):
        return torch.quantile(mat,mat.new_tensor([.1,.5,.9]),dim=0).numpy()
    for i,key in enumerate(ids):
        details.append(dict(id=key,cloud=rows[i]["cloud"],day=days[i],recent_n=int(n[i]),long_n=int(m[i]),
                            recent=float(recent[i].exp()),future=float(long[i].exp()),weight=float(weight[i]),
                            area=float(physical[i].exp()),sigma=float(history[i])))
    for label,mat in [("area",samples),("drag_area",drag),("density",future)]:
        for prob,values in zip((10,50,90),quant(mat.exp())):
            for r,v in zip(details,values):
                r[f"{label}_p{prob}"] = v
    save_csv(OUT/f"{panel}_{fold}_controls.csv",details)
    first,second = shared(nets),shared(point)
    for h in H:
        k = np.array([i for i,r in enumerate(rows) if str(h) in r["targets"]])
        with np.load(BASE/f"{panel}_{h}d.npz") as data:
            lookup = {key:i for i,key in enumerate(data["ids"])}
            index = [lookup[ids[i]] for i in k]
            dt = s.new_tensor((data["times"][index]-np.array([rows[i]["times"][-1] for i in k]))/86400)
        steps = step_counts(panel)[h]
        def correction(height,drivers):
            return torch.lerp(first(height,drivers),second(height,drivers),weight[k])
        def forecast(net,area,count=steps):
            return solve(s[k],dt,env,(j[k],f[k]),net,area[k].exp(),logtau[k].exp(),initial[k],count)
        out = dict(blend=forecast(correction,loga),anchored=forecast(None,physical+recent),
                   calibrated=forecast(None,physical+long),refined=forecast(None,physical+long,steps*2))
        states = []
        for chunk in range(0,DRAWS,5):
            batch = slice(chunk,chunk+5)
            ix = np.tile(k,5)
            def flat(y):
                return y[batch][:,k].flatten()
            z = solve(s[ix],dt.repeat(5),env,(j[ix],f[ix]),None,flat(drag).exp(),flat(t).exp(),flat(st),steps)
            states.append(z.reshape(5,len(k),8))
        np.savez(OUT/f"{panel}_{fold}_{h}.npz",index=index,draws=np.concatenate(states),**out)
        print(panel,fold,h,flush=True)


if __name__=="__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run,[(p,f) for p in ("sync","original") for f in FOLDS]))

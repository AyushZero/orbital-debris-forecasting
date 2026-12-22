"""Development comparisons with a common weather fix and joint ablations."""
import json
import numpy as np
import torch
from research.cloud_joint import Joint,prepare_joint,initial_rate,R
from research.cloud_joint_env import BASE,OUT,Atmosphere,Climate
from research.cloud_memory_train import event,SEEDS,WINDOWS
from research.cloud_density import forecast,OUT as DENSITY
from research.cloud_area import OUT as AREA
from research.cloud_area_audit import read
from research.cloud_benchmark import save_csv

FOLDS = ("fengyun","both2009","cosmos1408")


def restore(fold,keys):
    fit = json.loads((OUT/f"{fold}.json").read_text())
    assert set(fit["ids"]).isdisjoint(keys)
    nets = []
    for weights in fit["nets"]:
        net = Joint()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in weights.items()})
        nets.append(net.eval())
    return nets


def shared(nets):
    def correction(h,drivers):
        return torch.stack([net.density(h,drivers) for net in nets]).mean(0)
    return correction


@torch.no_grad()
def score(panel):
    env = Atmosphere()
    climate = Climate(env)
    rows = json.loads((BASE/f"{panel}.json").read_text())
    s,(j,f),x = prepare_joint(rows,env)
    areas = {r["id"]:float(r["encoder"]) for r in read(f"{panel}_area.csv")}
    old_area = s.new_tensor([areas[r["id"]] for r in rows])
    initial = initial_rate(s,env,(j,f),old_area)
    folds = np.array([event(r["cloud"]) for r in rows])
    params = s.new_zeros((len(SEEDS),len(rows),3))
    multiplier = s.new_zeros(len(rows))
    nets = {}
    for fold in FOLDS:
        k = np.where(folds==fold)[0]
        nets[fold] = restore(fold,[rows[i]["id"] for i in k])
        for seed,net in enumerate(nets[fold]):
            params[seed,k] = torch.stack(net(*(v[k] for v in x)),1)
        multiplier[k] = shared(nets[fold])(R*(s[k,6]*(1-s[k,2])-1),climate.drv[j[k]]).exp()
    area = params[:,:,0].log().mean(0).exp()
    tau,start = params[:,:,1:].mean(0).T
    assert torch.isfinite(params).all() and (area>0).all() and torch.isfinite(multiplier).all()
    save_csv(OUT/f"{panel}_controls.csv",[dict(id=r["id"],cloud=r["cloud"],area=float(area[i]),
        tau=float(tau[i]),initial=float(start[i]),multiplier=float(multiplier[i])) for i,r in enumerate(rows)])
    checks = []
    for h in WINDOWS:
        ids = np.array([i for i,r in enumerate(rows) if str(h) in r["targets"]])
        filename = f"{panel}_{h}d.npz"
        with np.load(BASE/filename) as old, np.load(DENSITY/"refined"/filename) as prev, np.load(AREA/filename) as encoder:
            assert old["ids"].tolist()==prev["ids"].tolist()==encoder["ids"].tolist()==[rows[i]["id"] for i in ids]
            times = old["times"]
            assert np.array_equal(times,encoder["times"]) and np.array_equal(times,prev["times"])
            states = dict(sgp4=old["sgp4"],fixed=prev["memory"],density=prev["learned"],
                          adaptive=prev["adaptive"],encoder=encoder["encoder"],direct=encoder["direct"])
        d = s.new_tensor((times-np.array([rows[i]["times"][-1] for i in ids]))/86400)
        steps = max(8,int(np.ceil(float(d.max())*2)))
        args = (s[ids],d,climate,(j[ids],f[ids]))
        states["weather_fix"] = forecast(*args,area=old_area[ids],initial_drag=initial[ids],steps=steps)
        states["no_density"] = forecast(*args,area=area[ids],tau=tau[ids],initial_drag=start[ids],steps=steps)
        for fold in FOLDS:
            b = np.where(folds[ids]==fold)[0]
            k = ids[b]
            model = shared(nets[fold])
            ix = j[k],f[k]
            variants = [("joint",model,area[k],tau[k],start[k],climate),
                        ("fixed_tau",model,area[k],15.,start[k],climate),
                        ("persistence",model,area[k],tau[k],start[k],env)]
            if h in (30,90,180):
                for seed,net in enumerate(nets[fold]):
                    variants.append((f"seed{seed}",net.density,*params[seed,k].T,climate))
            for name,g,a,t,c,atm in variants:
                if name not in states:
                    states[name] = np.empty((len(ids),8))
                states[name][b] = forecast(s[k],d[b],atm,ix,g,area=a,tau=t,initial_drag=c,steps=steps)
            if h in (30,90,180) and fold=="cosmos1408":
                fine = forecast(s[k],d[b],climate,ix,model,area=area[k],tau=tau[k],
                                initial_drag=start[k],steps=2*steps)
                base = states["joint"][b]
                ok = (base[:,6]*fine[:,6]).astype(bool)
                delta = np.linalg.norm(base[ok,:3]-fine[ok,:3],axis=1)
                checks.append(dict(h=h,n=len(k),valid=int(ok.sum()),changed=int(sum(fine[:,6]!=base[:,6])),
                    median=np.median(delta),p99=np.percentile(delta,99)))
        np.savez_compressed(OUT/filename,ids=np.array([rows[i]["id"] for i in ids]),times=times,**states)
        print(panel,h,"exits",int(sum(states["joint"][:,6]==0)),flush=True)
    save_csv(OUT/f"{panel}_checks.csv",checks)


if __name__=="__main__":
    torch.set_num_threads(1)
    for panel in ("sync","original"):
        score(panel)

"""Retrospective exposure diagnostics. Never pass future weather to forecasts."""
import json
import numpy as np
import torch
from research.cloud_ident_train import SOURCE,OUT,Joint
from research.cloud_phase_score import BASE,Atmosphere,Climate,prepare_joint
from research.cloud_density import R,forcing,integrate,initial,decode
from research.cloud_winding_exits import controls
from research.cloud_panel import save_csv


def restore(fold,rows):
    fit = json.loads((SOURCE/f"{fold}_circular.json").read_text())
    assert set(fit["ids"]).isdisjoint(r["id"] for r in rows)
    nets = []
    for state in fit["nets"]:
        net = Joint()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        nets.append(net.eval())
    return nets


def extended():
    # Original profile blocks only start at the earliest forecast date.
    from research.cloud_atmosphere import profiles
    env = Atmosphere()
    missing = np.setdiff1d((env.days[:,None]-np.arange(16)).ravel(),env.days)
    log,drv = profiles(missing)
    days = np.r_[env.days,missing]
    order = np.argsort(days)
    env.days = days[order]
    env.log = torch.from_numpy(np.vstack([env.log.numpy(),log])[order])
    env.drv = torch.from_numpy(np.vstack([env.drv.numpy(),drv])[order])
    return env


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    env = extended()
    climate = Climate(env)
    rows = [r for r in json.loads((BASE/"sync.json").read_text())
            if r["cloud"]=="cosmos2251" and "180" in r["targets"]]
    s,ix,x = prepare_joint(rows,env)
    j,f = ix
    q = initial([r["targets"]["180"][1] for r in rows])
    d = s.new_tensor([(r["targets"]["180"][0]-r["times"][-1])/86400 for r in rows])
    area,tau,start,net = controls(restore("both2009",rows),x)
    def rate(atm,days):
        return forcing(s[:,6]*R,s[:,2],s[:,0].cos(),atm,days,net,area=area)[0]
    def perigee(z):
        return R*(z[:,6]*(1-z[:,2])-1)
    assert np.all(env.days[j.numpy()-10]==env.days[j.numpy()]-10)
    past = torch.stack([rate(env,j-k) for k in range(1,11)]).mean(0)
    future = torch.stack([rate(env,j+k) for k in range(180)]).mean(0)
    base = rate(climate,j)
    data = dict(h0=perigee(s),target=perigee(q),area=area,raw=x[3],start=start,
                implied=(q[:,5]/s[:,5]).log()/(3*d),past=past,base=base,future=future)
    for key,atm,scale,obs in [("forecast",climate,1,False),("observed",env,1,True),
                              ("past_scaled",climate,x[4]/past,False),
                              ("lower",climate,.8,False)]:
        z,ok = integrate(s,d,atm,ix,net,area=area*scale,tau=tau,initial_drag=start,
                         steps=362,observed=obs)
        data[key] = perigee(z)
        data[key+"_valid"] = (ok&decode(z)[2]).int()
    save_csv(OUT/"probe_checked.csv",[dict(id=r["id"],**{k:v[i].item() for k,v in data.items()})
                               for i,r in enumerate(rows)])


if __name__=="__main__":
    run()

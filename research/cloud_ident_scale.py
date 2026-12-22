"""Structural scale symmetry and seed dispersion on synchronized forecasts."""
import json
import numpy as np
import torch
from research.cloud_ident_probe import restore,controls
from research.cloud_ident_train import OUT,FOLDS,event,model
from research.cloud_phase_score import BASE,Atmosphere,Climate,prepare_joint
from research.cloud_density import R,integrate,decode
from research.cloud_panel import save_csv


def shifted(net,factor):
    return lambda h,drivers: net(h,drivers)-np.log(factor)


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    env = Atmosphere()
    climate = Climate(env)
    rows = json.loads((BASE/"sync.json").read_text())
    summary = []
    for fold in FOLDS:
        group = [r for r in rows if event(r["cloud"])==fold and "180" in r["targets"]]
        s,ix,x = prepare_joint(group,env)
        h = R*(s[:,6]*(1-s[:,2])-1)
        drv = climate.drv[ix[0]]
        d = s.new_full((len(s),),180.)
        for name in ("circular","anchored","fixedarea","fixedrho"):
            if name=="circular":
                nets = restore(fold,group)
            else:
                nets = []
                fit = json.loads((OUT/f"{fold}_{name}.json").read_text())
                assert set(fit["ids"]).isdisjoint(r["id"] for r in group)
                for state in fit["nets"]:
                    net = model(name)
                    net.load_state_dict({k:s.new_tensor(v) for k,v in state.items()})
                    nets.append(net.eval())
            a = torch.stack([net(*x)[0].log() for net in nets])
            b = torch.stack([net.density(h,drv) for net in nets])
            metrics = {}
            for key,values in [("area",a),("rho",b),("product",a+b)]:
                metrics[key+"_sd"] = values.std(0).median().item()
            da,db = a-a.mean(0),b-b.mean(0)
            norm = da.norm()*db.norm()
            metrics["correlation"] = ((da*db).sum()/norm).item() if norm>1e-10 else ""
            area,tau,start,net = controls(nets,x)
            for factor in (1.,1.25):
                z,valid = integrate(s,d,climate,ix,shifted(net,factor),area=area*factor,
                                     tau=tau,initial_drag=start,steps=360)
                p,v,ok = decode(z)
                if factor==1:
                    ref,mask = p,valid&ok
                else:
                    metrics["changed"] = int((mask!=(valid&ok)).sum())
                    metrics["max_km"] = (p-ref)[mask&ok&valid].norm(dim=1).max().item()
            summary.append(dict(fold=fold,model=name,n=len(s),**metrics))
    save_csv(OUT/"scale.csv",summary)


if __name__=="__main__":
    run()

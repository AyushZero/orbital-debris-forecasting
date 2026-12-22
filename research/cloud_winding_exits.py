"""Swap one control at a time on day-180 synchronized validity disagreements."""
import json
import numpy as np
import torch
from research.cloud_winding_score import OUT,BASE,Joint,FOLDS,event,Atmosphere,Climate,prepare_joint
from research.cloud_joint_score import restore,shared
from research.cloud_density import integrate,decode,R
from research.cloud_panel import save_csv


def controls(nets,x):
    values = torch.stack([torch.stack(net(*x),1) for net in nets])
    return [values[:,:,0].log().mean(0).exp(),*values[:,:,1:].mean(0).T,shared(nets)]


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    panel = json.loads((BASE/"sync.json").read_text())
    env = Atmosphere()
    climate = Climate(env)
    details = []
    with np.load(BASE/"sync_180d.npz") as archive:
        times = dict(zip(archive["ids"],archive["times"]))
    for fold in FOLDS:
        rows = [r for r in panel if event(r["cloud"])==fold and "180" in r["targets"]]
        s,idx,x = prepare_joint(rows,env)
        ids = [r["id"] for r in rows]
        d = s.new_tensor([(times[r["id"]]-r["times"][-1])/86400 for r in rows])
        old = controls(restore(fold,ids),x)
        fit = json.loads((OUT/f"{fold}_circular.json").read_text())
        assert set(fit["ids"]).isdisjoint(ids)
        nets = []
        for weights in fit["nets"]:
            m = Joint()
            m.load_state_dict({key:s.new_tensor(value) for key,value in weights.items()})
            nets.append(m)
        new = controls(nets,x)
        trials = {}
        for name,k in [("previous",None),("circular",-1),("old_area",0),("old_tau",1),
                       ("old_start",2),("old_density",3)]:
            args = list(old if k is None else new)
            if k is not None and k>=0:
                args[k] = old[k]
            area,tau,start,model = args
            z,valid = integrate(s,d,climate,idx,model,area=area,tau=tau,initial_drag=start,steps=362)
            trials[name] = (valid&decode(z)[2]).numpy()
        for i,r in enumerate(rows):
            if trials["previous"][i] and trials["circular"][i]:
                continue
            row = dict(id=r["id"],cloud=r["cloud"])
            for name,values in (("previous",old),("circular",new)):
                for label,v in zip(("area","tau","start"),values):
                    row[name+"_"+label] = float(v[i])
                row[name+"_density"] = float(values[-1](R*(s[i:i+1,6]*(1-s[i:i+1,2])-1),
                                                         climate.drv[idx[0][i:i+1]]).exp())
            row.update({name+"_valid":int(v[i]) for name,v in trials.items()})
            details.append(row)
    if details:
        save_csv(OUT/"exit_swaps.csv",details)
    print(len(details),"objects with one or both invalid")


if __name__=="__main__":
    run()

"""Retrospective driver and rate audit, never used as model inputs."""
import json
import numpy as np
import torch
from research.cloud_area import BASE,initial,R
from research.cloud_area_audit import read
from research.cloud_density import Atmosphere,forecast
from research.cloud_panel import save_csv

OUT = BASE.parent/"cloud-joint-v1"


def run():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    env = Atmosphere()
    records = {r["id"]:r for r in json.loads((BASE/"sync.json").read_text())}
    area = {r["id"]:r for r in read("sync_area.csv")}
    rows = [r for r in read("sync_scores.csv") if r["h"]=="180" and r["cloud"]=="cosmos1408"]
    group = [records[r["id"]] for r in rows]
    s = initial([r["history"][-1] for r in group])
    q = initial([r["targets"]["180"][1] for r in group])
    d = s.new_tensor([float(r["days"]) for r in rows])
    j,f = env.index(group)
    x = s.new_tensor([float(area[r["id"]]["encoder"]) for r in rows])
    direct = s.new_tensor([float(area[r["id"]]["direct"]) for r in rows])
    past = np.array([env.log[k-10:k,14].exp().mean().item() for k in j])
    now = env.log[j,14].exp().numpy()
    future = np.array([env.log[k:k+180,14].exp().mean().item() for k in j])
    print("450 km density past,now,future",np.median([past,now,future],axis=1))
    failed = np.array([int(r["encoder_failed"]) for r in rows],bool)
    print("target perigee km",np.percentile((R*(q[:,6]*(1-q[:,2])-1)).numpy()[failed],[0,50,100]))
    result = []
    for name,a,mode,obs in [("encoder",x,"memory",False),("direct",direct,"memory",False),
             ("encoder_actual",x,"memory",True),("direct_actual",direct,"memory",True),
             ("encoder_frozen",x,"frozen",False),("direct_frozen",direct,"frozen",False)]:
        for h in (30,90,180):
            y = forecast(s,d-180+h,env,(j,f),area=a,mode=mode,observed=obs,steps=2*(h+1))
            if name=="encoder" and h==180:
                assert np.array_equal(failed,y[:,6]==0)
            for subset,mask in [("exits",failed),("others",~failed)]:
                ids = [i for i,r in enumerate(group) if mask[i] and str(h) in r["targets"] and y[i,6]]
                target = initial([group[i]["targets"][str(h)][1] for i in ids]) if ids else None
                rate = (y[ids,7]-target[:,5].numpy())*1440*180/np.pi if ids else []
                result.append(dict(model=name,h=h,subset=subset,n=mask.sum(),failures=sum(y[mask,6]==0),
                    rate_pairs=len(ids),rate_bias=np.median(rate) if ids else ""))
    save_csv(OUT/"exit_causes.csv",result)


if __name__=="__main__":
    run()

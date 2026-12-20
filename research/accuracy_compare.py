"""Compare reference and experimental positions on a prefix without targets."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from astropy.time import Time

from debris.prepare import DAY, transform
from research.propagation import history, run
from research.accuracy_guard import SignedPhase


from research.sgp4_states import clone, features
from research.accuracy_fit import PhaseODE, inputs, rotate, SEEDS, EPOCHS, ROOT

BUNDLE = Path(__file__).resolve().parents[1]/'examples'/'phase_guard.json'


def reference(sat,epoch):
    time = Time(epoch,format="unix",scale="utc")
    code,p,v = sat.sgp4(time.jd1,time.jd2)
    if code:
        return None,code
    return transform([(epoch,*p,*v,0)])[0,1:7]/1000,0


@torch.no_grad()
def predict(rows,folder,physics):
    p,t,d,x = inputs(rows,physics)
    angles = []
    if isinstance(folder,dict):
        weights = folder["hybrid" if physics else "neural"]
        if folder["version"]!=1 or len(weights)!=len(SEEDS):
            raise ValueError("Invalid phase model bundle")
        for state in weights:
            model = SignedPhase()
            model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
            angles.append(model.eval()(d,x))
        return rotate(p,t,torch.stack(angles).mean(0)).numpy()
    for seed in SEEDS:
        item = torch.load(folder/f"{seed}-{EPOCHS}.pt",weights_only=True,map_location="cpu")
        if (item["physics"],item["seed"],item["epoch"]) != (physics,seed,EPOCHS):
            raise ValueError("Incompatible weights")
        model = PhaseODE()
        model.load_state_dict(item["model"])
        angles.append(model.eval()(d,x))
    return rotate(p,t,torch.stack(angles).mean(0)).numpy()


def compare(data,folder=None):
    x,sats,weather = history(data)
    result = run(data)
    origin = x[-1,0]
    sat = sats[origin]
    f = features(x,sat,{str(d):w for d,w in weather.items()})
    smooth = clone(sat,f["median_b"])
    ode = {r["day"]:(np.array(r["position_m"])/1000).tolist() for r in result["coupled"]["states"]}
    forecasts,rows,eligible = [],[],[]
    for day in data["days"]:
        p,code = reference(sat,origin+day*DAY)
        item = dict(day=day,sgp4_code=code,sgp4_m=None if code else (1000*p[:3]).tolist())
        forecasts.append(item)
        if code:
            continue
        s,err = reference(smooth,origin+day*DAY)
        item.update(smooth_code=err,smooth_m=None if err else (1000*s[:3]).tolist())
        if day not in (7,30) or folder is None:
            continue
        r = dict(**f,actual_days=day,ode=ode.get(day))
        for key,values in (("base",p),("smooth",p if err else s)):
            r.update({key+"_"+a:b for a,b in zip("xyzuvw",values)})
        rows.append(r)
        eligible.append(item)
    if rows:
        for name,physics in (("hybrid",True),("neural",False)):
            for item,pos in zip(eligible,predict(rows,folder if isinstance(folder,dict) else folder/name,physics)):
                item[name+"_m"] = (1000*pos).tolist()
                item["numerical_unavailable"] = item["day"] not in ode
    result["phase_model"] = "bounded" if isinstance(folder,dict) else ("original" if folder else None)
    result["comparison"] = forecasts
    result["comparison_scope"] = "GCRS positions only. Experimental ML at days 7 and 30. No covariance."
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--bounded",action="store_true",help="Use the experimental bounded neural ODE")
    group.add_argument("--experimental",action="store_true",help="Use local accuracy-v1 weights")
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(compare(json.loads(args.input.read_text(encoding="utf-8-sig")),
                             ROOT/"fit" if args.experimental else (json.loads(BUNDLE.read_text()) if args.bounded else None)),indent=2,allow_nan=False))


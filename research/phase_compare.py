"""Experimental phase ODE forecasts. Export and descriptive cap check on validation only."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import torch
from research.phase_windows import OUT,features,propagate,tangent,atomic,DAY
from research.phase_study import Residual,SEEDS,distance,pack,interval,save_csv
from research.propagation import history
from debris.prepare import transform

BUNDLE = Path(__file__).resolve().parents[1]/"examples/phase_rolling.json"


@torch.no_grad()
def shifts(x,d,z,m,bundle):
    estimates = []
    for weights in bundle["weights"]:
        net = Residual()
        net.load_state_dict({k:torch.tensor(a,dtype=torch.double) for k,a in weights.items()})
        estimates.append(net.eval()(x,d,z,m))
    return torch.stack(estimates).mean(0)


def cap(s,d,p):
    limit = p.norm(dim=1)*.01*(d/30).square()
    return limit*torch.tanh(s/limit)


def audit():
    folder = OUT/"models"
    for name,digest in json.loads((folder/"complete.json").read_text()).items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest
    cfg = json.loads((folder/"config.json").read_text())
    assert hashlib.sha256((OUT/"windows.json").read_bytes()).hexdigest()==cfg["data"]
    bundle = dict(arm="rolling",seeds=SEEDS,weights=[])
    for seed in SEEDS:
        item = torch.load(folder/f"rolling-{seed}-60.pt",weights_only=True,map_location="cpu")
        bundle["weights"].append({k:v.tolist() for k,v in item["model"].items()})
    val = [r for r in json.loads((OUT/"windows.json").read_text()) if r["split"]=="validation"]
    x,d,z,m,p,u,q = pack(val)
    s = shifts(x,d,z,m,bundle)
    np.testing.assert_allclose(s.numpy(),json.loads((folder/"shifts.json").read_text())["rolling"],
                               atol=1e-10,rtol=0)
    if BUNDLE.exists():
        assert json.loads(BUNDLE.read_text())["weights"]==bundle["weights"]
    else:
        atomic(BUNDLE,bundle)
    baseline = (p-q).norm(dim=1).numpy()
    bounded = distance(cap(s,d,p),p,u,q).numpy()
    rows = []
    for h in (7,30):
        idx = [i for i,r in enumerate(val) if r["h"]==h]
        a,b = bounded[idx],baseline[idx]
        lo,hi = interval(a,b,[val[i] for i in idx])
        rows.append(dict(h=h,n=len(a),median=np.median(a),mean=a.mean(),p90=np.quantile(a,.9),
                         wins=int(sum(a<b)),low=lo,high=hi,worst_increase=max(a-b)))
        print(rows[-1])
    save_csv(OUT/"cap.csv",rows)
    save_csv(OUT/"cap_individual.csv",[dict(id=r["id"],h=r["h"],km=bounded[i]) for i,r in enumerate(val)])


def compare(data):
    x,sats,_ = history(data)
    days = data["days"]
    if not days or any(d not in (7,30) for d in days):
        raise ValueError("Use only 7 and 30 days")
    if x[-1,0]-x[0,0]<7*DAY:
        raise ValueError("Need at least seven days of history")
    f,peri,z,m = features(list(sats.values()),x[:,0])
    d = torch.tensor(days,dtype=torch.double)
    s = shifts(torch.tensor([f]*len(d),dtype=torch.double),d,z*torch.ones_like(d),
               m*torch.ones_like(d),json.loads(BUNDLE.read_text()))
    out = []
    for i,day in enumerate(days):
        state = propagate(list(sats.values())[-1],day)
        if state is None:
            out.append(dict(day=day,unavailable=True))
            continue
        p,v = state
        u = tangent(p,v)
        limited = cap(s[i:i+1],d[i:i+1],torch.tensor(p[None]))[0].item()
        angles = np.array([0,s[i].item(),limited])/np.linalg.norm(p)
        points = np.outer(np.cos(angles),p)+np.outer(np.sin(angles),u)
        positions = transform([(x[-1,0]+day*DAY,*a,*v,0.) for a in points])[:,1:4]
        out.append(dict(day=day,**dict(zip(("sgp4_m","rolling_m","capped_m"),positions.tolist()))))
    return dict(frame="GCRS",experimental=True,perigee_km=peri,positions=out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit",action="store_true")
    parser.add_argument("input",type=Path,nargs="?")
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.audit:
        audit()
    elif args.input:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        data["days"] = [d for d in data["days"] if d in (7,30)]
        print(json.dumps(compare(data),indent=2,allow_nan=False))
    else:
        parser.error("Supply an orbit JSON or --audit")

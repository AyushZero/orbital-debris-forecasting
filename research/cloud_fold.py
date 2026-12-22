"""Small transfer replay excluding the entire Fengyun family, including added rows."""
from itertools import product
import json
import numpy as np
import torch
from research.cloud_panel import OUT,CLEAN,atomic
from research.native_transfer_train import dataset,groups,train
from research.native_msis import controls,scale_height,solve,objective,initial,decode,coefficients


def run():
    torch.set_num_threads(1)
    rows,x,s,d = dataset()
    keys = {k for k,c in json.loads((CLEAN/"index.json").read_text()).items() if c=="fengyun"}
    keep = [r for r in rows if r["group"]!="1999-025" and r["id"] not in keys
            and r["pair"][0][9:14]!="99025"]
    tr,val,_ = groups(keep,"combined")
    assert all(r["id"] not in keys for r in tr+val)
    a = [r["j"] for r in tr]
    b = [r["j"] for r in val]
    print("train/validation",len(a),len(b),flush=True)
    # One prespecified adaptive mode, original three transfer seeds.
    fit = train(tr,x[a],s[a],d[a],"adaptive")
    X,u = controls(x[b],fit)
    q = decode(initial([r["target"] for r in val]))[0]
    H = scale_height([r["pair"] for r in val],s[b])
    rates = coefficients(s[b])
    h = np.array([r["h"] for r in val])
    losses = []
    for params in product((0,.25,.5,1),(0,.25,.5,1),(1,.5,0)):
        _,p,_,ok = solve(s[b],d[b],X,u,fit["mode"],H,params,rates)
        err = (p-q).norm(dim=1).numpy()
        err[~ok.numpy()] = 20000
        losses.append((float(objective(err,h)),params))
    best = min(losses)
    atomic(OUT/"fengyun_fold.json",dict(fit=fit,settings=best[1],validation=losses,
        train_ids=sorted({r["id"] for r in tr}),validation_ids=sorted({r["id"] for r in val})))
    print(best)


if __name__=="__main__":
    run()

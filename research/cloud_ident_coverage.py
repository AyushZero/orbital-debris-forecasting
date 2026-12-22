"""Check cloud selection and per-seed coverage on the 180-day panel."""
import json
import numpy as np
import torch
from research.cloud_ident_audit import (OUT,BASE,predictions,geometry,circular_w1,latitude_arg,
                                        save_csv,PRIMARY,FOLDS)


def run():
    torch.set_num_threads(1)
    ids,ref,states = predictions("sync",180)
    lookup = {r["id"]:r["cloud"] for r in json.loads((BASE/"sync.json").read_text())}
    gate = {}
    for fold in FOLDS:
        with np.load(OUT/f"sync_{fold}_gate.npz") as data:
            gate.update(zip(data["ids"],data["gate"]))
    active = np.array([gate[k] for k in ids])
    for field in ("",*(f"_seed{i}" for i in range(5))):
        np.testing.assert_allclose(states["hybrid"+field],np.where(active[:,None],
            states["point"+field],states["individual"+field]),equal_nan=True)
    labels = np.array([lookup[k] for k in ids])
    cases,metrics = [],[]
    for name in PRIMARY:
        y = states[name]
        ok = y[:,6].astype(bool)
        for cloud in sorted(set(labels)):
            idx = labels==cloud
            for group in ("available","paired_sgp4","core"):
                mask = idx & ok
                if group=="paired_sgp4":
                    mask &= states["sgp4"][:,6].astype(bool)&states["hybrid"][:,6].astype(bool)
                if group=="core":
                    for other in ("sgp4","individual","circular","harmonic","winding","point","hybrid"):
                        mask &= states[other][:,6].astype(bool)
                p,v = y[mask,:3],y[mask,3:6]
                q,w = ref[mask,:3],ref[mask,3:6]
                metrics.append(dict(model=name,cloud=cloud,group=group,n=idx.sum(),
                    routed=(idx&active).sum(),matched=mask.sum(),**geometry(p,q),
                    angular_w1_deg=circular_w1(latitude_arg(p,v),latitude_arg(q,w))))
        for i in np.where((labels=="cosmos2251")&(states["circular"][:,6]==0))[0]:
            valid = [int(states[f"{name}_seed{k}"][i,6]) for k in range(5)
                     if f"{name}_seed{k}" in states]
            cases.append(dict(id=ids[i],model=name,routed=int(active[i]),valid=int(ok[i]),
                seed_valid=sum(valid) if valid else "",
                km=np.linalg.norm(y[i,:3]-ref[i,:3]) if ok[i] else ""))
    save_csv(OUT/"selection.csv",metrics)
    save_csv(OUT/"cases.csv",cases)


if __name__=="__main__":
    run()

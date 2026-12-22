"""Matched atmospheric controls on the existing development panels."""
import csv
import json
import numpy as np
import torch
from research.native_msis import ROOT, BASE, scale_height, objective
from research.native_transfer import controls, propagate, initial, decode
from research.native_transfer_train import dataset, groups, FOLDS


def run():
    torch.set_num_threads(1)
    rows,x,s,d=dataset()
    settings=json.loads((ROOT/"settings.json").read_text())
    with (ROOT/"scores.csv").open() as f:
        records=list(csv.DictReader(f))
    scores=[]
    validation=[]
    for fold in ["combined",*FOLDS]:
        fit=json.loads((BASE/(fold+".json")).read_text())
        mix,blend,velocity=settings[fold]
        assert mix==1
        _,val,test=groups(rows,fold)
        for panel in (val,test):
            j=[r["j"] for r in panel]
            X,u=controls(x[j],fit)
            H,profile=scale_height([r["pair"] for r in panel],s[j],daily=True)
            q=decode(initial([r["target"] for r in panel]))[0]
            h=np.array([r["h"] for r in panel])
            errors={}
            for name,height in [("learned",None),("constant",35.),("msis",H),("daily",H)]:
                _,p,_,ok=propagate(s[j],d[j],X,u,fit["mode"],atmosphere=height,
                    blend=blend,velocity=velocity,log_density=profile if name=="daily" else None)
                err=(p-q).norm(dim=1).numpy()
                err[~ok.numpy()]=20000
                errors[name]=err
            if panel is val:
                loss={k:objective(v,h) for k,v in errors.items()}
                best=min(loss,key=loss.get)
                validation.append([fold,best,*loss.values()])
                print(fold,best,flush=True)
                continue
            for i,r in enumerate(panel):
                rec=records[len(scores)]
                assert (fold,r["id"],r["epoch"],h[i])==(rec["fold"],rec["id"],rec["epoch"],int(rec["h"]))
                assert np.isclose(errors["msis"][i],float(rec["calibrated"]),atol=1e-5)
                scores.append((fold,h[i],[float(rec["sgp4"]),*(a[i] for a in errors.values()),errors[best][i]]))
    assert len(scores)==len(records)
    with (ROOT/"height_validation.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["fold","selected",*errors],*validation])
    with (ROOT/"height_summary.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow("panel days n model median mean p90 p97 failures wins_sgp4 wins_msis".split())
        for fold in ["pooled","combined",*FOLDS]:
            for day in (1,3,7):
                a=np.array([e for k,h,e in scores if day==h and
                            (k==fold or (fold=="pooled" and k!="combined"))])
                for name,v in zip(["sgp4",*errors,"selected"],a.T):
                    writer.writerow([fold,day,len(v),name,*np.round([np.median(v),v.mean(),
                        *np.percentile(v,[90,97])],3),sum(v==20000),sum(v<a[:,0]),sum(v<a[:,3])])


if __name__=="__main__":
    run()

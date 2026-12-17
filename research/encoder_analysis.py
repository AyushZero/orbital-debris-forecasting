"""Inspect held-out prefix A/m behavior and evaluate the original supplementary cohort."""
import argparse
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from debris.run import prefix, FOLDS, fingerprint
from debris.prepare import CLEAN,atomic
from debris.report import read
from debris.model import Hybrid
from research.catalogue_reference import save_csv
from research.extension import score
from research.finish_pilots import DEST,ROOT
from research.tle_pool import records

EVENTS=("cosmos1408","fengyun","both2009")


@torch.no_grad()
def run(model,fold):
    source=ROOT/fold/"seed0"/model
    pilot=read(source/"manifest.json")
    check=read(DEST/f"{model}-{fold}.json")
    ck=source/"checkpoint.pt"
    assert check["weights"]==fingerprint([ck])
    assert pilot["code"]==fingerprint(sorted(Path("debris").glob("*.py")))
    net=Hybrid(model).eval()
    net.load_state_dict(torch.load(ck,weights_only=True)["model"])
    original=Path("results/extension")/fold/"n64"
    ids=read(original/"manifest.json")["ids"]
    output=DEST/model/fold
    output.mkdir(parents=True,exist_ok=True)
    index=read(CLEAN/"index.json")
    keys=sorted(k for k,c in index.items() if c in FOLDS[fold])
    assert set(ids)<=set(keys) and len(set(ids))==64 and not set(ids)&set(pilot["test"])
    assert not set(keys)&set(pilot["train"])
    config=dict(model=model,fold=fold,ids=ids,hash=fingerprint([ck,Path(__file__),
                  Path("research/extension.py"),Path("research/catalogue_reference.py"),
                  CLEAN/"index.json",CLEAN/"weather.json",original/"scores.csv",*[CLEAN/f"{k}.npy" for k in keys]]))
    stamp=output/"manifest.json"
    if stamp.exists() and read(stamp)!=config:
        raise ValueError("Changed analysis inputs")
    atomic(stamp,config)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    areas=[]
    for key in keys:
        track=np.load(CLEAN/f"{key}.npy")
        info=prefix(track)
        if info is None:
            continue
        a,b=net.area(info[1])
        assert torch.isfinite(a) and abs(b)<=3
        areas.append(dict(id=key,cloud=index[key],origin=track[info[0],0],area=float(a),log_offset=float(b)))
    save_csv(output/"areas.csv",areas)
    forecast=[]
    refs={r["id"]:r for r in records(original/"scores.csv")}
    for key in ids:
        path=output/(key+".json")
        if not path.exists():
            row=score(np.load(CLEAN/f"{key}.npy"),weather,{model:net})
            atomic(path,dict(id=key,**row))
        r=read(path)
        if "epoch" in r:
            assert r["epoch"]==float(refs[key]["epoch"])
        else:
            assert r["status"]==refs[key]["status"]
        forecast.append(r)
    save_csv(output/"scores.csv",forecast)
    a=np.array([r["area"] for r in areas])
    summary=dict(fold=fold,model=model,eligible=len(a),minimum=a.min(),maximum=a.max(),
        p05=np.quantile(a,.05),median=np.median(a),p95=np.quantile(a,.95),
        cv=np.std(a)/np.mean(a),saturated=sum(abs(r["log_offset"])>=2.95 for r in areas),
        status=Counter(r["status"] for r in forecast))
    atomic(output/"complete.json",summary)
    print(summary,flush=True)


def compare():
    matched=[]
    stats=[]
    for fold in EVENTS:
        base=Path("results/extension")/fold/"n64"
        table=records(base/"three-way.csv")
        enc,joint=[{r["id"]:r for r in records(DEST/k/fold/"scores.csv")} for k in ("encoder","joint")]
        assert set(enc)==set(joint)==set(read(base/"manifest.json")["ids"])
        cases=[]
        for ref in table:
            key=ref["id"]
            if enc[key]["status"]!="paired" or joint[key]["status"]!="paired":
                continue
            assert ref["epoch"]==enc[key]["epoch"]==joint[key]["epoch"]
            cases.append(dict(fold=fold,id=key,epoch=ref["epoch"],fixed=float(ref["fixed_error_km"]),
               density=float(ref["density_error_km"]),sgp4=float(ref["sgp4_km"]),
               encoder=float(enc[key]["encoder_error_km"]),joint=float(joint[key]["joint_error_km"])))
        matched.extend(cases)
        for model in ("fixed","density","encoder","joint","sgp4"):
            y,a,b=[np.array([r[k] for r in cases]) for k in (model,"fixed","sgp4")]
            stats.append(dict(event=fold,model=model,n=len(y),median_km=np.median(y),p90_km=np.quantile(y,.9),
                wins_fixed=int(sum(y<a)),delta_fixed=np.median(y-a),wins_sgp4=int(sum(y<b)),delta_sgp4=np.median(y-b)))
    save_csv(DEST/"matched.csv",matched)
    save_csv(DEST/"summary.csv",stats)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("model",choices=("encoder","joint","compare"))
    p.add_argument("fold",nargs="?",choices=EVENTS)
    args=p.parse_args()
    if args.model=="compare":
        compare()
    elif args.fold:
        run(args.model,args.fold)
    else:
        p.error("Supply the event holdout")

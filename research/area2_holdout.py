"""Frozen, late-tracking Resurs O1 stress test. January 2021 archive start."""
import csv
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from sgp4.api import Satrec
from debris.prepare import CLEAN,RAW,atomic,utc
from debris.import_spacetrack import sha256
from debris.run import prefix,fingerprint
from debris.report import read
from research import transfer_data,transfer_score
from research.area2_data import features,OUT
from research.area2_fit import Selector,grid
from research.area2_rollout import score_one
from research.compiled_orbit import propagate
from research.tle_pool import records
from research.catalogue_reference import save_csv
from research.adaptation_audit import intervals
from research.area2_guard import adjust

NAME="resurs-late"
FOLDER=transfer_data.root(NAME)
CONFIG=("1994-074","RESURS O1 DEB",utc("2021-01-01"))


def prepare():
    FOLDER.mkdir(exist_ok=True)
    satcat=RAW/"space-track/satcat.csv"
    paths=[RAW/"space-track"/f"tle{n}.txt.zip" for n in (2021,2022)]
    cfg={p.name:sha256(p) for p in [satcat,*paths,Path("research/transfer_data.py")]}
    stamp=FOLDER/"source.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed source")
    atomic(stamp,cfg)
    with satcat.open(newline="",encoding="utf-8-sig") as f:
        members={r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                 if r["OBJECT_TYPE"]=="DEBRIS" and r["SATNAME"].strip()==CONFIG[1]
                 and r["INTLDES"].startswith(CONFIG[0])}
    assert members and set(members).isdisjoint(read(CLEAN/"index.json"))
    assert set(members).isdisjoint({r["id"] for r in records(OUT/"selection.csv")})
    files=[transfer_data.extract(p,members,FOLDER) for p in paths]
    if not (FOLDER/"prepared.json").exists():
        with patch.dict(transfer_data.EVENTS,{NAME:CONFIG}):
            transfer_data.build(NAME,members,files,cfg)
    print(read(FOLDER/"prepared.json"))


@torch.no_grad()
def predict(feat,norm,models):
    seq=torch.tensor(np.clip((np.array(feat["series"])-norm["mean"])/norm["std"],-5,5))[None]
    ctx=torch.tensor(np.clip((np.array(feat["context"])-norm["context_mean"])/norm["context_std"],-5,5))[None]
    mask=torch.ones(1,seq.shape[1],1,dtype=torch.float64)
    w=np.mean([net(seq,ctx,mask).numpy()[0] for net in models],axis=0)
    return float(np.exp(w@np.log(grid(feat["prior"]))))


def evaluate():
    torch.set_num_threads(1)
    prep=read(FOLDER/"prepared.json")
    fit=read(OUT/"fit-complete.json")
    norm=read(OUT/"fit/manifest.json")["normalize"]
    weights=[OUT/"fit"/f"seed{i}.pt" for i in range(5)]
    models=[]
    for path in weights:
        net=Selector().double()
        state=torch.load(path,weights_only=True)
        assert state["epoch"]==120
        net.load_state_dict(state["model"])
        models.append(net.eval())
    for row in records(OUT/"estimates.csv")[::71]:
        y=predict(read(OUT/"features"/(row["id"]+".json")),norm,models)
        assert abs(y-float(row["ensemble"]))<1e-12
    nets=transfer_score.load_models()
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    rows={r["id"]:r for r in records(FOLDER/"eligibility.csv") if r["horizon"]=="30" and r["status"]=="eligible"}
    assert len(rows)==prep["counts"]["30"]["eligible"]
    sats={k:{} for k in rows}
    with (FOLDER/"elements.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k=r["id"]
            if k in rows and float(r["epoch"])<=float(rows[k]["origin"]):
                s=Satrec.twoline2rv(r["one"],r["two"])
                assert s.satnum==int(k)
                sats[k][float(r["epoch"])]=s
    dest=OUT/"holdout"
    dest.mkdir(exist_ok=True)
    cfg=dict(hash=fingerprint([Path(__file__),*weights,OUT/"fit/manifest.json",OUT/"fit-complete.json",
        FOLDER/"prepared.json",Path("research/area2_rollout.py"),Path("research/area2_data.py"),
        Path("research/compiled_orbit.py"),Path("research/area2_guard.py"),*[FOLDER/"tracks"/(k+".npy") for k in rows]]))
    if (dest/"manifest.json").exists() and read(dest/"manifest.json")!=cfg:
        raise ValueError("Changed holdout implementation")
    atomic(dest/"manifest.json",cfg)
    data=[]
    for k,r in rows.items():
        path=dest/(k+".matched.json")
        if not path.exists():
            x=np.load(FOLDER/"tracks"/(k+".npy"))
            assert list(x[:prefix(x)[0]+1,0])==sorted(sats[k])
            feat=features(sats[k],weather)
            a=predict(feat,norm,models)
            estimates=dict(ensemble=a,scalar=float(np.clip(feat["prior"]*fit["scalar"],.002,.2)),shared=fit["shared"])
            estimates.update(adjust(feat,estimates))
            result=score_one(("holdout",dict(cloud=NAME,id=k,origin=r["origin"],epoch=r["epoch"]),estimates))
            with patch.object(transfer_score,"propagate",propagate):
                old=transfer_score.one(x,sats[k],weather,nets,[r])[0]
            assert abs(old["energy_area"]-feat["prior"])<1e-12
            atomic(path,dict(id=k,epoch=r["epoch"],area=a,prior_area=feat["prior"],**result["errors"],
                 **{n:old.get(n+"_km") for n in transfer_score.ALL}))
        data.append(read(path))
        if len(data)%32==0:
            print(len(data),len(rows),flush=True)
    save_csv(dest/"scores.csv",data)
    table=[]
    for m in ("ensemble","scalar","shared","fixed","encoder","joint","density","sgp4","guard_ensemble","guard_scalar"):
        pairs=[r for r in data if r[m] is not None and r["energy"] is not None]
        a,b=[np.array([r[n] for r in pairs]) for n in ("energy",m)]
        lo,hi=intervals(a,b)
        table.append(dict(model=m,eligible=len(data),failed=sum(r[m] is None for r in data),
            paired=len(a),median=np.median(b),energy=np.median(a),wins=int(sum(b<a)),
            median_delta=np.median(b-a),low=lo,high=hi))
    save_csv(dest/"summary.csv",table)
    atomic(dest/"complete.json",dict(n=len(data),energy_failures=sum(r["energy"] is None for r in data)))


if __name__=="__main__":
    if sys.argv[1:]==["prepare"]:
        prepare()
    elif sys.argv[1:]==["score"]:
        evaluate()
    else:
        raise ValueError("Specify prepare or score")

"""Replay only frozen, chronological models on isolated independent catalogue cohorts."""
import csv
from collections import Counter
from pathlib import Path
import argparse
import numpy as np
import torch
from astropy.time import Time
from sgp4.api import Satrec
from debris.model import Hybrid
from debris.run import context,prefix,fingerprint
from debris.prepare import CLEAN,DAY,transform,atomic
from debris.report import read
from debris.import_spacetrack import sha256
from debris.fast_forecast import propagate
from research.energy_area import daily
from research.catalogue_reference import save_csv,error_metrics,label
from research.transfer_data import root
from research.cz6a_data import OUT
from research.tle_pool import records

PILOT=Path("results/pilot/cosmos1408/seed0")
MODELS=("fixed","density","encoder","joint")
ALL=(*MODELS,"energy","sgp4")


def load_models():
    nets={}
    config=read(PILOT/"fixed/manifest.json")
    assert config["code"]==fingerprint(sorted(Path("debris").glob("*.py")))
    assert config["reference"]==.02 and config["step"]==60 and not config["disable"]
    for k in MODELS:
        assert read(PILOT/k/"manifest.json")==dict(config,model=k)
        done=read(PILOT/k/"complete.json")
        net=Hybrid(k).eval()
        if k!="fixed":
            ck=torch.load(PILOT/k/"checkpoint.pt",weights_only=True)
            assert ck["updates"]==done["updates"]
            net.load_state_dict(ck["model"])
        nets[k]=net
    return nets


def angles(net,features):
    a,b=net.area(features)
    return float(a),float(b)


@torch.no_grad()
def one(x,sats,weather,nets,meta):
    i,features=prefix(x)
    start=x[i]
    assert start[0]==max(sats)
    sat=sats[start[0]]
    energy=daily(sats,weather)
    areas={k:angles(net,features)[0] for k,net in nets.items()}
    areas["energy"]=energy["area"]
    results=[]
    # Separate integrations preserve each horizon's original step grid.
    for m in meta:
        h=int(m["horizon"])
        j=label(x,i,h)
        assert j is not None and x[j,0]==float(m["epoch"]) and start[0]==float(m["origin"])
        target=x[j]
        dur=target[0]-start[0]
        stop=[*range(DAY,int(dur),DAY),dur]
        env=context(weather,start,dur,"persistence")
        t=Time(target[0],format="unix",scale="utc")
        status,p,v=sat.sgp4(t.jd1,t.jd2)
        row=dict(id=m["id"],days=h,epoch=target[0],origin=start[0],window_cut=int(m["window_cut"]),
                 energy_status=energy["estimate"],sgp4_status=str(status))
        if not status:
            y=transform([(target[0],*p,*v,sat.bstar)])[0]
            row["sgp4_km"]=error_metrics(y[1:7],target[1:7])["error_km"]
        for name,area in areas.items():
            row[name+"_area"]=area
            model=nets["fixed" if name=="energy" else name]
            try:
                final=list(propagate(model,torch.tensor(start[1:7]),env,area,stop,60.))[-1]
                row[name+"_km"]=error_metrics(final.numpy(),target[1:7])["error_km"]
                row[name+"_status"]="ok"
            except ArithmeticError:
                row[name+"_status"]="failed"
        results.append(row)
    return results


def summarize(rows):
    summary=[]
    for h in (7,30):
        group=[r for r in rows if r["days"]==h]
        for label_name,subset in (("all",group),("complete_window",[r for r in group if not r["window_cut"]])):
            common=[r for r in subset if all(k+"_km" in r for k in ALL)]
            for k in ALL:
                values=[r[k+"_km"] for r in subset if k+"_km" in r]
                result=dict(days=h,scope=label_name,model=k,eligible=len(subset),failed=len(subset)-len(values),matched=len(common))
                if values:
                    result["available_median_km"]=np.median(values)
                if common:
                    e,a,b=[np.array([r[n+"_km"] for r in common]) for n in (k,"fixed","sgp4")]
                    assert np.isfinite(e).all()
                    result.update(median_km=np.median(e),p90_km=np.quantile(e,.9),
                        wins_fixed=int(sum(e<a)),wins_sgp4=int(sum(e<b)),delta_fixed=np.median(e-a),delta_sgp4=np.median(e-b))
                summary.append(result)
    return summary


def main(name):
    folder=OUT if name=="cz6a-v1" else root(name)
    dest=folder/"frozen"
    dest.mkdir(exist_ok=True)
    prep=read(folder/"prepared.json")
    assert sha256(folder/"elements.csv")==prep["elements"] and sha256(folder/"eligibility.csv")==prep["eligibility"]
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    nets=load_models()
    groups={}
    for row in records(folder/"eligibility.csv"):
        if row["status"]=="eligible":
            groups.setdefault(row["id"],[]).append(row)
    assert set(groups).isdisjoint(read(CLEAN/"index.json"))
    cfg=dict(event=name,ids=list(groups),inputs=fingerprint([Path(__file__),Path("research/energy_area.py"),
        Path("research/catalogue_reference.py"),folder/"prepared.json",CLEAN/"weather.json",
        *[PILOT/k/"checkpoint.pt" for k in MODELS[1:]],*[folder/"tracks"/(k+".npy") for k in groups]]))
    stamp=dest/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Inputs changed")
    atomic(stamp,cfg)
    sats={k:{} for k in groups}
    with (folder/"elements.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k=r["id"]
            if k in groups and float(r["epoch"])<=float(groups[k][0]["origin"]):
                sat=Satrec.twoline2rv(r["one"],r["two"])
                assert sat.satnum==int(k)
                sats[k][float(r["epoch"])]=sat
    rows=[]
    for pos,(k,meta) in enumerate(groups.items(),1):
        path=dest/(k+".json")
        if not path.exists():
            x=np.load(folder/"tracks"/(k+".npy"))
            assert sorted(sats[k])==list(x[:prefix(x)[0]+1,0])
            atomic(path,one(x,sats[k],weather,nets,meta))
        saved=read(path)
        assert [(r["id"],r["epoch"]) for r in saved]==[(k,float(m["epoch"])) for m in meta]
        rows.extend(saved)
        if pos%16==0:
            print(name,pos,len(groups),flush=True)
    assert len(rows)==sum(v.get("eligible",0) for v in prep["counts"].values())
    save_csv(dest/"scores.csv",rows)
    save_csv(dest/"summary.csv",summarize(rows))
    atomic(dest/"complete.json",dict(objects=len(groups),rows=len(rows),counts=Counter(r["days"] for r in rows)))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("event",choices=("cz6a-v1","noaa17","yunhai","cz6a"))
    main(p.parse_args().event)

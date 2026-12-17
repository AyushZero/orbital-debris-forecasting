"""Optional helper to precompute an unscored slice of a running transfer_score job.
The main job remains the only writer of summaries. Workers never replace a score.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from debris.prepare import CLEAN
from debris.run import prefix,fingerprint
from debris.report import read
from research import transfer_score as experiment
from research.transfer_data import root
from research.tle_pool import records


def main(event,shard,total):
    if not 0<shard<total:
        raise ValueError("Shard zero belongs to the main job")
    folder=root(event)
    dest=folder/"frozen"
    cfg=read(dest/"manifest.json")
    keys=cfg["ids"]
    assert cfg["event"]==event
    assert cfg["inputs"]==fingerprint([Path(experiment.__file__),Path("research/energy_area.py"),
        Path("research/catalogue_reference.py"),folder/"prepared.json",CLEAN/"weather.json",
        *[experiment.PILOT/k/"checkpoint.pt" for k in experiment.MODELS[1:]],*[folder/"tracks"/(k+".npy") for k in keys]])
    group={k:[] for k in keys[len(keys)*shard//total:len(keys)*(shard+1)//total]}
    for row in records(folder/"eligibility.csv"):
        if row["id"] in group and row["status"]=="eligible":
            group[row["id"]].append(row)
    sats={k:{} for k in group}
    import csv
    with (folder/"elements.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k=r["id"]
            if k in group and float(r["epoch"])<=float(group[k][0]["origin"]):
                s=Satrec.twoline2rv(r["one"],r["two"])
                assert s.satnum==int(k)
                sats[k][float(r["epoch"])]=s
    nets=experiment.load_models()
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    for i,k in enumerate(reversed(group),1):
        path=dest/f"{k}.json"
        if path.exists():
            continue
        x=np.load(folder/"tracks"/(k+".npy"))
        assert sorted(sats[k])==list(x[:prefix(x)[0]+1,0])
        result=experiment.one(x,sats[k],weather,nets,group[k])
        tmp=path.with_suffix(f".worker-{shard}")
        tmp.write_text(json.dumps(result,allow_nan=False))
        # On Windows rename refuses to replace a file created by the coordinator.
        if path.exists():
            assert read(path)==result
        else:
            try:
                tmp.rename(path)
            except FileExistsError:
                assert read(path)==result
        if i%32==0:
            print(event,shard,i,len(group),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("event",choices=("noaa17","yunhai","cz6a"))
    p.add_argument("shard",type=int)
    p.add_argument("total",type=int)
    args=p.parse_args()
    main(args.event,args.shard,args.total)

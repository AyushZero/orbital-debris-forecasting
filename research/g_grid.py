"""G01 frozen cohort and extended area grid with per-object restart."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import hashlib
import numpy as np
from research import area2_data as data, area2_rollout as rollout
from research.h16 import load, read, seal, digest, log, save_csv

ROOT = Path("results/g-v1")
FACTORS = np.array([.25,.5,1,2,4,8,16,32])


def select():
    rows = [r for r in load(data.OUT/"selection.csv") if r["split"]!="evaluation"]
    eligible = load(data.REF/"events-30d.csv")
    for cloud in data.EARLY:
        choices = [r for r in eligible if r["cloud"]==cloud and r["status"]=="ok"]
        choices.sort(key=lambda r:hashlib.sha256(r["id"].encode()).digest())
        assert [r["id"] for r in choices[:96]] == [r["id"] for r in rows if r["cloud"]==cloud]
        for r in choices[96:120]:
            rows.append(dict(cloud=cloud,id=r["id"],split="reserved",origin=r["origin"],epoch=r["epoch"]))
    assert len({r["id"] for r in rows})==len(rows)==360
    return rows


def grid_job(row):
    key = row["id"]
    prior = read(data.OUT/"features"/f"{key}.json")["prior"]
    old = read(data.OUT/"grid"/f"{key}.json")
    assert old["id"]==key and float(old["epoch"])==float(row["epoch"])
    areas = np.clip(prior*FACTORS,.002,.2)
    known = {v:old["errors"][k] for k,v in old["areas"].items()}
    assert np.allclose(areas[:5],list(old["areas"].values()))
    new = {str(i):float(a) for i,a in enumerate(areas) if a not in known}
    if new:
        with patch.object(rollout,"OUT",ROOT):
            result = rollout.score_one(("extra",row,new))
        known.update({a:result["errors"][k] for k,a in new.items()})
    return dict(id=key,split=row["split"],cloud=row["cloud"],unique=len(set(areas)),
                **{str(i):known[a] for i,a in enumerate(areas)})


def main():
    for name in ("extra","features","test","fit"):
        (ROOT/name).mkdir(parents=True,exist_ok=True)
    rows = select()
    save_csv(ROOT/"selection.csv",rows)
    paths = [Path(__file__),Path("G_PROTOCOL.md"),ROOT/"selection.csv",data.CLEAN/"weather.json",
             data.REF/"events-30d.csv",Path(rollout.__file__),Path(data.__file__),Path("research/compiled_orbit.py")]
    paths.extend(data.CLEAN/(r["id"]+".npy") for r in rows)
    paths.extend(data.OUT/k/(r["id"]+".json") for r in rows[:288] for k in ("features","grid"))
    sources = sorted(data.RAW.glob("gp-annual-20[01]*.csv"))
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths+sources})
    log("G01 inputs sealed. 240 fit, 48 validation, 72 reserved. Building the fixed 8-factor grid.")
    with ProcessPoolExecutor(max_workers=4) as pool:
        scores = list(pool.map(grid_job,rows[:288],chunksize=3))
    save_csv(ROOT/"grid.csv",scores)
    log("G01 grid.csv saved. Preparing held-out prefix features.")
    pending = [dict(r,origin=float(r["origin"]),epoch=float(r["epoch"])) for r in rows[288:]
               if not (ROOT/"features"/(r["id"]+".json")).exists()]
    if pending:
        sats = data.extract(pending,sources)
        weather = {int(k):v for k,v in read(data.CLEAN/"weather.json").items()}
        for r in pending:
            key = r["id"]
            data.atomic(ROOT/"features"/(key+".json"),data.features(sats[key],weather))
    files = [ROOT/"grid.csv",ROOT/"inputs.json",*sorted((ROOT/"features").glob("*.json"))]
    assert len(files)==74
    seal(ROOT/"grid-complete.json",{p.as_posix():digest(p) for p in files})
    log("G01 complete. G02 run python -m research.g_fit for five paired seeds and frozen evaluation.")


if __name__=="__main__":
    main()

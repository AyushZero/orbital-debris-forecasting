"""Calibrate with 2024 neighbours. The prediction interface accepts geometry only."""
from pathlib import Path
import sys
import numpy as np
from research.h13 import ROOT,read,digest,seal,load,log
from research.rolling_eval import threshold,col
from research.calendar_recalibrate import calibration

VARIANTS = {"eccentricity":["ecc"],"perigee":["perigee"],"joint":["ecc","perigee"]}


def observations(group,year):
    folder=ROOT/str(year)
    path=folder/(group+".csv")
    receipt=read(folder/(group+"-scores.json"))
    assert digest(path)==receipt["table"]
    rows=[r for r in load(path) if r["status"]=="ok"]
    assert len(rows)==receipt["matched"]==len({(r["day"],r["id"]) for r in rows})
    return rows


def multipliers(training,ratios,queries):
    if len(training)!=len(ratios) or not np.all(np.isfinite(ratios)) or np.any(ratios<0):
        raise ValueError("Invalid calibration residuals")
    dimensions=training.std(axis=0)
    active=dimensions>0
    k=min(len(training),max(40,(len(training)+1)//2))
    global_q=threshold(ratios)
    factors=[]
    for point in queries:
        delta=(training[:,active]-point[active])/dimensions[active]
        distances=np.sum(delta**2,axis=1)
        boundary=np.partition(distances,k-1)[k-1]
        local_q=threshold(ratios[distances<=boundary])
        factors.append(np.sqrt(global_q*local_q))
    return np.array(factors)


def freeze():
    inputs={}
    for group in read(ROOT/"selected.json")["groups"]:
        past=observations(group,2024)
        path=ROOT/"2024"/(group+"-calibration.json")
        params=read(path)
        ratios=col(past,"sgp4")/col(past,"sgp4_frozen")
        assert params["source"]==digest(ROOT/"2024"/(group+".csv"))
        assert params["factor"]==threshold(ratios)
        inputs[group]=digest(path)
    assert inputs
    seal(ROOT/"geometry.json",dict(script=digest(Path(__file__)),calibration=inputs,variants=VARIANTS))
    log("H13c sealed 2024 factors and geometry implementation before 2025 evaluation.")


def predict(group,past,test):
    manifest=read(ROOT/"geometry.json")
    assert manifest["script"]==digest(Path(__file__))
    path=ROOT/"2024"/(group+"-calibration.json")
    assert digest(path)==manifest["calibration"][group]
    params=calibration(past,min(col(test,"origin")))
    assert params["factor"]==read(path)["factor"]
    base=col(test,"sgp4_frozen")
    ratios=col(past,"sgp4")/col(past,"sgp4_frozen")
    predictions=dict(group=base*params["factor"],frozen=base,
        local_constant=np.full(len(test),params["constant"]),global_constant=col(test,"global_constant"),
        history=col(test,"history_radius"),bstar=col(test,"bstar_radius"))
    for name,keys in VARIANTS.items():
        train=np.column_stack([col(past,k) for k in keys])
        query=np.column_stack([col(test,k) for k in keys])
        predictions[name]=base*multipliers(train,ratios,query)
    return predictions


if __name__=="__main__":
    if sys.argv[1:]!=["freeze"]: raise ValueError("Specify freeze")
    freeze()

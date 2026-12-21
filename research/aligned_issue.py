"""Seal estimates before accessing any target positions."""
from pathlib import Path
from research.aligned_forecast import forecast,read,DAY,DEST
from research.orbit_transfer import observed,Satrec,transform,reference
from research.full_train import lock,digest,FAIL
from research.arc_motion import OUT
import torch


if __name__=="__main__":
    torch.set_num_threads(1)
    inputs=[DEST/f"holdout-{y}.json" for y in (2021,2023)]
    files=[*inputs,DEST/"tail.json",DEST/"selected.json",OUT/"robust/rolling.json",
           *Path("research").glob("aligned_*.py"),*Path("research").glob("arc_*.py"),
           *Path("data/raw/sentinel-precise").glob("*.EOF")]
    assert read(DEST/"selected.json")["sha"]==digest(DEST/"tail.json")
    lock(DEST/"freeze.json",dict(primary="tail vs sgp4 by parent, day 30",secondary="day 7 and previous model",
          penalty=FAIL,files={str(p):digest(p) for p in files}))
    predictions=[]
    for path in inputs:
        for record in read(path):
            sats=[Satrec.twoline2rv(*s) for s in record["tle"]]
            x=transform([observed(s) for s in sats])[:,:7]
            assert x[-1,0]==record["origin"]
            hs=sorted(record["epochs"],key=int)
            times=[record["epochs"][h] for h in hs]
            outputs=forecast(x,[(t-x[-1,0])/DAY for t in times],True)
            for h,t,out in zip(hs,times,outputs):
                ref,code=reference(sats[-1],t)
                predictions.append(dict(id=record["id"],cloud=record["cloud"],h=int(h),epoch=t,
                        sgp4=None if code else ref[:3].tolist(),**out))
    lock(DEST/"predictions.json",predictions)
    print(len(predictions))

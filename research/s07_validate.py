"""Fresh validation under the locked S07b protocol."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import numpy as np
from research import s07_report
from research.s07_freeze import FROZEN,EVENT,track
from research.s07_orbit import (ROOT, MASKS,setup,estimate,predict,prefix,label,DAY,rtn,atomic,
                                 g,read,load,save_csv,receipt,log,data)
METHODS = (*MASKS,"fixed","guarded")


def guard(perigee):
    return "control" if perigee<550. else "coupled"


def one(row):
    path = ROOT/("transfer" if row["cloud"]==EVENT else "early")/(row["id"]+".json")
    if path.exists():
        return read(path)
    x = track(row["cloud"],row["id"])
    i = prefix(x)[0]
    indices = {h:j for h in (7,30) if (j:=label(x,i,h)) is not None}
    assert x[i,0]==float(row["origin"]) and x[indices[30],0]==float(row["epoch"])
    targets = {h:x[j,0]-x[i,0] for h,j in indices.items()}
    net,weather = setup()
    area = float(row["area"])
    info,params = estimate(x[:i+1],area,net,weather)
    info["guard"] = guard(info["perigee"])
    params["fixed"] = np.array([0.,0.,.02/area-1])
    preds = predict(x[:i+1],area,params,net,weather,targets)
    scores = []
    for m in METHODS:
        source = info["guard"] if m=="guarded" else m
        shift,dp,da = params[source]
        for h,j in indices.items():
            pred = preds[source,h]
            r = dict(id=row["id"],cloud=row["cloud"],method=m,horizon=h,days=targets[h]/DAY,
                     phase=shift,dp=dp,area=area*(1+da),failed=int(pred is None),km=g.FAIL_KM)
            if pred is not None:
                vec = rtn(pred,x[j,1:7])
                r.update(km=float(np.linalg.norm(vec)),radial=vec[0],along=vec[1],normal=vec[2])
            scores.append(r)
    result = dict(audit=dict(**row,**info),scores=scores)
    atomic(path,result)
    return result


def main():
    for name in ("inputs","complete"):
        g.verify(FROZEN/(name+".json"))
    g.verify(ROOT/"orbit/inputs.json")
    g.verify(ROOT/"reserve/complete.json")
    choices = load(FROZEN/"choices.csv")
    with ProcessPoolExecutor(5) as pool:
        for name,clouds,n in (("early",data.EARLY,72),("transfer",(EVENT,),48)):
            dest = ROOT/name
            dest.mkdir(exist_ok=True)
            receipt(dest/"inputs.json",[Path(__file__),Path(s07_report.__file__),ROOT/"orbit/inputs.json",
                                       FROZEN/"complete.json",ROOT/"reserve/complete.json"])
            rows = [r for r in choices if r["cloud"] in clouds]
            assert len(rows)==n
            if not (dest/"complete.json").exists():
                scores,audit = [],[]
                for i,(row,result) in enumerate(zip(rows,pool.map(one,rows)),1):
                    assert result["audit"]["id"]==row["id"]
                    assert {r["method"] for r in result["scores"] if r["horizon"]==30}==set(METHODS)
                    scores.extend(result["scores"])
                    audit.append(result["audit"])
                    if i%24==0:
                        log(f"S07b2 {name} {i}/{n} checked.")
                save_csv(dest/"individual.csv",scores)
                save_csv(dest/"audit.csv",audit)
                receipt(dest/"complete.json",[dest/"inputs.json",dest/"individual.csv",dest/"audit.csv",
                                              *[dest/(r["id"]+".json") for r in rows]])
                log(f"S07b2 {name} {len(scores)} scores, {sum(s['failed'] for s in scores)} failures.")
            with patch.object(s07_report,"MASKS",METHODS):
                s07_report.report(dest,clouds)


if __name__=="__main__":
    main()

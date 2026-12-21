"""Retrospective comparison against the already scored launch groups."""
from research.xyz_predict import (ROOT,read,lock,np,transform,Satrec,observed,FAIL,
                                  predict,torch,ProcessPoolExecutor,DAY)
from research.phase_study import save_csv
from research.xyz_audit import OUT,RUN


def forecast(r):
    x=transform([observed(Satrec.twoline2rv(*pair)) for pair in r["tle"]])[:,:7]
    hs=sorted(r["epochs"],key=int)
    days=[(r["epochs"][h]-r["origin"])/DAY for h in hs]
    return dict(zip(map(int,hs),predict(x,days,RUN/"weights.json")))


if __name__=="__main__":
    torch.set_num_threads(1)
    rows=read(ROOT/"errors.json")
    inputs={(y,r["id"]):r for y in (2022,2024) for r in read(ROOT/f"inputs-{y}.json") if r["split"]=="external"}
    keys=sorted({(r["year"],r["id"]) for r in rows})
    with ProcessPoolExecutor(4) as pool:
        forecasts=dict(zip(keys,pool.map(forecast,[inputs[k] for k in keys],chunksize=2)))
    labels={y:read(ROOT/f"labels-{y}.json") for y in (2022,2024)}
    targets=transform([observed(Satrec.twoline2rv(*labels[r["year"]][r["id"]][str(r["h"])])) for r in rows])
    for r,t in zip(rows,targets):
        key=r["year"],r["id"]
        assert t[0]==inputs[key]["epochs"][str(r["h"])]
        z=forecasts[key][r["h"]]
        r["pilot"]=r.pop("direct")
        for name in ("direct","unified","prior_xyz","phase"):
            e=FAIL if z[name] is None else float(np.linalg.norm(t[1:4]/1000-z[name]))
            if name!="direct":
                assert abs(e-r[name])<1e-6
            r[name]=e
    OUT.mkdir(exist_ok=True)
    lock(OUT/"replay.json",rows)
    save_csv(OUT/"replay.csv",rows)
    print(len(rows),len(keys))

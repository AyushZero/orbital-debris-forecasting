"""Locked 2025 evaluation on launch groups disjoint from the first comparison."""
from research.high_fit import ROOT,read,lock,np,torch,estimate
from research.high_energy import attach,batches,encode,Satrec,observed,transform
from research.full_train import digest
from pathlib import Path

if __name__=="__main__":
    torch.set_num_threads(1)
    files=[ROOT/x for x in ("high-weights.json","high-geometry.json","high-labels.json","high-inputs.json")]
    files.extend(Path("research").glob("high_*.py"))
    lock(ROOT/"high-freeze.json",{str(f):digest(f) for f in files})
    histories=batches(read(ROOT/"high-inputs.json"))
    rows=[attach(encode(r),histories[r["id"]]) for r in read(ROOT/"high-geometry.json")]
    assert all(r["per"]>700 for r in rows)
    assert not {r["cloud"] for r in rows}&{r["cloud"] for r in read(ROOT/"external.json")}
    arms=estimate(rows)
    pred=[dict(id=r["id"],cloud=r["cloud"],h=r["h"],sgp4=r["sgp4"],
               **{k:v[i].tolist() for k,v in arms.items()}) for i,r in enumerate(rows)]
    lock(ROOT/"high-predictions.json",pred)
    labels=read(ROOT/"high-labels.json")
    target=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in rows])
    scores=[]
    for z,r,y in zip(rows,pred,target):
        assert abs(z["origin"]+z["days"]*86400-y[0])<.001
        scores.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],
            **{k:float(np.linalg.norm(y[1:4]/1000-r[k])) for k in [*arms,"sgp4"]}))
    lock(ROOT/"high-errors.json",scores)
    for h in (7,30):
        sub=[r for r in scores if r["h"]==h]
        for k in [*arms,"sgp4"]:
            e=np.array([r[k] for r in sub])
            print(h,len(sub),k,np.round([np.median(e),e.mean(),np.quantile(e,.9),
                sum(r[k]<r["sgp4"] for r in sub),sum(r[k]<r["previous"] for r in sub)],3))

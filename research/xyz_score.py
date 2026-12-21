"""Frozen parent test, paired comparisons, and launch-cluster intervals."""
from research.xyz_predict import ROOT,read,lock,Path,digest,np,transform,Satrec,observed,FAIL
from research.phase_study import save_csv


def report(scores):
    for h in (7,30):
        for lo,hi in ((0,445),(445,700),(700,2100),(0,2100)):
            sub=[r for r in scores if r["h"]==h and lo<=r["per"]<hi]
            if not sub:
                continue
            clouds=np.array([r["cloud"] for r in sub])
            ii=[np.where(clouds==g)[0] for g in sorted(set(clouds))]
            print(h,lo,hi,len(sub),len(ii))
            a,b=[np.array([r[m] for r in sub]) for m in ("unified","sgp4")]
            for m in ("unified","phase","direct","prior_xyz","sgp4"):
                e=np.array([r[m] for r in sub])
                print(m,np.round([np.median(e),np.mean(e),np.quantile(e,.9),sum(e==FAIL),sum(e<b)],2))
            deltas=[]
            for trial in np.random.default_rng(533).integers(len(ii),size=(3000,len(ii))):
                idx=np.concatenate([ii[j] for j in trial])
                deltas.append(np.median(a[idx])-np.median(b[idx]))
            print("interval",np.round(np.quantile(deltas,[.025,.975]),2))


if __name__=="__main__":
    for p,sha in read(ROOT/"protocol.json")["files"].items():
        assert digest(Path(p))==sha
    lock(ROOT/"seal.json",dict(predictions=digest(ROOT/"forecasts.json"),score=digest(Path(__file__))))
    pred=read(ROOT/"forecasts.json")
    labels={y:read(ROOT/f"labels-{y}.json") for y in (2022,2024)}
    epochs={(y,r["id"]):r["epochs"] for y in labels for r in read(ROOT/f"inputs-{y}.json")}
    target=transform([observed(Satrec.twoline2rv(*labels[r["year"]][r["id"]][str(r["h"])])) for r in pred])
    scores=[]
    for r,y in zip(pred,target):
        assert y[0]==epochs[r["year"],r["id"]][str(r["h"])]
        err={m:FAIL if r[m] is None else float(np.linalg.norm(y[1:4]/1000-r[m]))
             for m in ("unified","phase","direct","prior_xyz","sgp4")}
        scores.append(dict(id=r["id"],year=r["year"],h=r["h"],cloud=r["cloud"],per=r["per"],**err))
    lock(ROOT/"errors.json",scores)
    save_csv(ROOT/"errors.csv",scores)
    report(scores)

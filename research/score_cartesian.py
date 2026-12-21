"""Matched scoring with all forecast failures retained."""
from research.cartesian_forecast import ROOT,read,lock,np,digest,Path
from research.orbit_transfer import Satrec,observed,transform
from research.full_train import FAIL,save_csv


def main():
    for p,sha in read(ROOT/"freeze.json")["files"].items():
        assert digest(Path(p))==sha
    lock(ROOT/"seal.json",dict(predictions=digest(ROOT/"issued.json"),script=digest(Path(__file__))))
    issued=read(ROOT/"issued.json")
    labels={y:read(ROOT/f"labels-{y}.json") for y in (2021,2023,2025)}
    epochs={(y,r["id"]):r["epochs"] for y in labels for r in read(ROOT/f"inputs-{y}.json")}
    truth=transform([observed(Satrec.twoline2rv(*labels[r["year"]][r["id"]][str(r["h"])])) for r in issued])
    methods=("candidate","previous","cartesian","sgp4")
    scores=[]
    for r,z in zip(issued,truth):
        assert epochs[r["year"],r["id"]][str(r["h"])]==z[0]
        err={m:FAIL if r[m] is None else float(np.linalg.norm(z[1:4]/1000-r[m])) for m in methods}
        scores.append(dict(id=r["id"],year=r["year"],h=r["h"],cloud=r["cloud"],per=r["per"],**err))
    lock(ROOT/"errors.json",scores)
    save_csv(ROOT/"errors.csv",scores)
    for h in (7,30):
        for lo,hi in [(0,445),(445,700),(700,2100),(0,2100)]:
            sub=[r for r in scores if r["h"]==h and lo<=r["per"]<hi]
            groups=np.array([r["cloud"] for r in sub])
            a,b=[np.array([r[m] for r in sub]) for m in ("candidate","sgp4")]
            print(h,lo,hi,len(sub),"wins",sum(a<b),"groups",len(set(groups)))
            for m in methods:
                x=np.array([r[m] for r in sub])
                print(m,np.round([np.median(x),np.mean(x),np.quantile(x,.9),sum(x==FAIL)],2))
            if len(sub)>0:
                ii=[np.where(groups==g)[0] for g in sorted(set(groups))]
                deltas=[]
                for trial in np.random.default_rng(128).integers(len(ii),size=(2500,len(ii))):
                    idx=np.concatenate([ii[j] for j in trial])
                    deltas.append(np.median(a[idx])-np.median(b[idx]))
                print("interval",np.round(np.quantile(deltas,[.025,.975]),2))


if __name__=="__main__":
    main()

"""One-shot comparison with cluster resampling at launch-group level."""
from research.dynamic_fit import ROOT,lock,read,np,FAIL,save_csv,digest
from research.orbit_transfer import Satrec,observed,transform
from pathlib import Path


def main():
    for path,sha in read(ROOT/"protocol.json")["files"].items():
        assert digest(Path(path))==sha
    lock(ROOT/"score-seal.json",dict(predictions=digest(ROOT/"predictions.json"),scorer=digest(Path(__file__))))
    pred=read(ROOT/"predictions.json")
    labels=read(ROOT/"labels.json")
    times={r["id"]:r["epochs"] for r in read(ROOT/"inputs-2025.json")}
    target=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in pred])
    errors=[]
    methods=("primary","j4","early","sgp4")
    for r,y in zip(pred,target):
        assert times[r["id"]][str(r["h"])]==y[0]
        err={m:FAIL if r[m] is None else float(np.linalg.norm(y[1:4]/1000-r[m])) for m in methods}
        errors.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],**err))
    lock(ROOT/"errors.json",errors)
    save_csv(ROOT/"errors.csv",errors)
    for h in (7,30):
        sub=[r for r in errors if r["h"]==h]
        a,b=[np.array([r[m] for r in sub]) for m in ("primary","sgp4")]
        clouds=np.array([r["cloud"] for r in sub])
        groups=[np.where(clouds==c)[0] for c in sorted(set(clouds))]
        print(h,len(a),sum(a<b),sum(np.median(a[g])<np.median(b[g]) for g in groups),len(groups))
        for m in methods:
            e=np.array([r[m] for r in sub])
            print(m,np.round([np.median(e),e.mean(),np.quantile(e,.9),max(e),sum(e==FAIL)],3))
        diffs=[]
        for trial in np.random.default_rng(513).integers(len(groups),size=(5000,len(groups))):
            i=np.concatenate([groups[j] for j in trial])
            diffs.append(np.median(a[i])-np.median(b[i]))
        print("paired interval",np.quantile(diffs,[.025,.975]))


if __name__=="__main__":
    main()

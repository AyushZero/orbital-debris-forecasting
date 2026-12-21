"""Score the locked, unseen-parent forecasts without model selection."""
from research.transfer_issue import ROOT,lock,digest,read,FAIL,np,save_csv
from research.orbit_transfer import observed,Satrec,transform
from pathlib import Path


def main():
    for file,sha in read(ROOT/"freeze.json")["hashes"].items():
        assert digest(Path(file))==sha
    rows=read(ROOT/"issued.json")
    assert len(rows)==len({(r["id"],r["h"]) for r in rows})==191
    lock(ROOT/"sealed.json",dict(predictions=digest(ROOT/"issued.json"),scorer=digest(Path(__file__))))
    labels=read(ROOT/"labels.json")
    times={r["id"]:r["epochs"] for r in read(ROOT/"inputs.json")}
    target=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in rows])
    errors=[]
    for r,y in zip(rows,target):
        assert times[r["id"]][str(r["h"])]==y[0]
        e={k:FAIL if r[k] is None else float(np.linalg.norm(y[1:4]/1000-r[k])) for k in ("sgp4","tail","new")}
        errors.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],**e))
    lock(ROOT/"errors.json",errors)
    save_csv(ROOT/"errors.csv",errors)
    for h in (7,30):
        sub=[r for r in errors if r["h"]==h]
        groups=sorted({r["cloud"] for r in sub})
        ids=np.array([r["cloud"] for r in sub])
        a,o,b=[np.array([r[k] for r in sub]) for k in ("new","tail","sgp4")]
        print(h,len(sub),sum(a<b),sum(a<o))
        for z in (a,o,b):
            print(np.round([np.median(z),np.mean(z),np.quantile(z,.9),np.max(z),sum(z==FAIL)],3))
        for n in (1,5):
            subset=[g for g in groups if sum(ids==g)>=n]
            print("parent wins",n,sum(np.median(a[ids==g])<np.median(b[ids==g]) for g in subset),len(subset))
        print([(g,int(sum(ids==g)),round(float(np.median(a[ids==g])),1),round(float(np.median(b[ids==g])),1)) for g in groups])


if __name__=="__main__":
    main()

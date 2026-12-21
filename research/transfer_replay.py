"""Recompute previous-method comparisons with all original covariates restored."""
from research.transfer_issue import read,ROOT,OUT,DEST,position,features,np,torch,FAIL
from research.transfer_fit import weather,lock
from research.orbit_transfer import transform,observed,Satrec
import csv


def main():
    torch.set_num_threads(1)
    w=weather()
    with (DEST/"validation.csv").open() as f:
        expected={(r["id"],int(r["h"])):float(r["tail"]) for r in csv.DictReader(f)}
    for r in read(OUT/"aligned.json"):
        p=position(features(r,w),"tail")
        assert abs(np.linalg.norm(np.array(p)-r["truth"])-expected[r["id"],r["h"]])<1.e-5
    labels=read(ROOT/"labels.json")
    rows=read(ROOT/"geometry.json")
    targets=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in rows])
    result=[]
    for r,y in zip(rows,targets):
        p=position(features(r,w),"tail")
        result.append(dict(id=r["id"],h=r["h"],tail=FAIL if p is None else float(np.linalg.norm(np.array(p)-y[1:4]/1000))))
    lock(ROOT/"tail-corrected.json",result)
    errors=read(ROOT/"errors.json")
    for h in (7,30):
        pairs=[(a["new"],b["tail"]) for a,b in zip(errors,result) if a["h"]==h]
        new,old=np.array(pairs).T
        print(h,len(new),sum(new<old),np.median(old),old.mean())


if __name__=="__main__":
    main()

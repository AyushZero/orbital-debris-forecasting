"""Matched retraining to isolate the contribution of historical propagation errors."""
from research.native_train import ROOT,json,np,torch,train,initial,groups,FOLDS,controls,propagate,csv,reference


def main():
    torch.set_num_threads(1)
    data=np.load(ROOT/"prefix.npz")
    x,s=[torch.tensor(data[k]) for k in ("x","s")]
    x[:,7:15]=0
    rows=json.loads((ROOT/"rows.json").read_text())
    for i,r in enumerate(rows):
        r["j"]=i
    d=s.new_tensor([r["d"] for r in rows])
    out=[]
    for fold in ["combined",*FOLDS]:
        tr,_,test=groups(rows,fold)
        j=[r["j"] for r in tr]
        model=train(x[j],s[j],d[j],initial([r["target"] for r in tr]))
        j=[r["j"] for r in test]
        _,p,v,ok=propagate(s[j],d[j],controls(x[j],model))
        for r,q,valid in zip(test,p.tolist(),ok.tolist()):
            truth,sgp=reference(r)
            out.append(dict(fold=fold,id=r["id"],epoch=r["epoch"],h=r["h"],error=np.linalg.norm(np.subtract(q,truth)) if valid else 20000.))
    with (ROOT/"no_innovations.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=out[0])
        w.writeheader()
        w.writerows(out)
    for combined in (True,False):
        for h in (1,3,7):
            a=[r["error"] for r in out if (r["fold"]=="combined")==combined and r["h"]==h]
            print(combined,h,len(a),np.median(a),np.mean(a))


if __name__=="__main__":
    main()

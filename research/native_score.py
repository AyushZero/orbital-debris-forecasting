import csv
from research.native_train import ROOT,torch,np,json,controls,reference,decode,initial
from research.native_forces import perturb


def main():
    torch.set_num_threads(1)
    rows=json.loads((ROOT/"rows.json").read_text())
    z=np.load(ROOT/"prefix.npz")
    x,s=[torch.from_numpy(z[k]) for k in ("x","s")]
    issued=json.loads((ROOT/"issued.json").read_text())
    scores=list(csv.DictReader((ROOT/"scores.csv").open()))
    for name in sorted({r["fold"] for r in issued}):
        fit=json.loads((ROOT/(name+".json")).read_text())
        idx=[k for k,r in enumerate(issued) if r["fold"]==name]
        for i in range(0,len(idx),256):
            keys=idx[i:i+256]
            j=[issued[k]["j"] for k in keys]
            p,v,ok=perturb(s[j],s.new_tensor([rows[k]["d"] for k in j]),controls(x[j],fit),[rows[k]["pair"] for k in j])
            q=decode(initial([rows[k]["target"] for k in j]))[0]
            for k,dist,valid in zip(keys,(p-q).norm(dim=1).tolist(),ok):
                scores[k]["extended"]=dist if valid else 20000.
    with (ROOT/"ablation.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)
    val=[r for r in scores if r["split"]=="validation" and r["fold"]=="combined"]
    test=[r for r in scores if r["split"]=="test"]
    groups={"validation":val,"folds":[r for r in test if r["fold"]!="combined"],
            "extra":[r for r in test if r["fold"]=="combined" and r["source"]!="fresh"],
            "archive":[r for r in test if r["source"]=="fresh"]}
    groups.update({k:[r for r in test if r["fold"]==k] for k in sorted(set(r["fold"] for r in test)-{"combined"})})
    for name,g in groups.items():
        for h in ("1","3","7"):
            a=np.array([[float(r[m]) for m in ("sgp4","neural","extended")] for r in g if r["h"]==h])
            print(name,h,len(a),np.median(a,0).round(2),sum(a[:,1]<a[:,0]),"mean",a.mean(0).round(1))


if __name__=="__main__":
    main()

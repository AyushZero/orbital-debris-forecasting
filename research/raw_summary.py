"""Equal-event summaries and pointwise results are separate."""
from research.raw_cv import ROOT,FOLDS,VARIANTS,csv,np


def main():
    metrics=("sgp4","fixed","shape",*VARIANTS,"selected")
    all_rows=[]
    for event in FOLDS:
        with (ROOT/f"{event}-test.csv").open() as f:
            all_rows.extend(csv.DictReader(f))
    with (ROOT/"summary.csv").open("w",newline="") as dest:
        w=csv.writer(dest)
        w.writerow(["population","days","n","objects",*metrics,"wins","p90_sgp4","p90_selected","failures_sgp4"])
        for event in [*FOLDS,"pooled"]:
            for h in ("1","3","7"):
                g=[r for r in all_rows if r["h"]==h and (event=="pooled" or r["group"]==event)]
                if not g:
                    continue
                a=np.array([[float(r[k]) for k in metrics] for r in g])
                assert np.isfinite(a).all()
                w.writerow([event,h,len(g),len(set(r["id"] for r in g)),*np.median(a,0).round(2),
                            sum(a[:,-1]<a[:,0]),*np.percentile(a[:,[0,-1]],90,axis=0).round(2),sum(a[:,0]==20000)])
    print(len(all_rows),len({r["id"] for r in all_rows}))
    for m in metrics:
        losses=[np.mean([np.log1p(float(r[m])) for r in all_rows if r["group"]==k]) for k in FOLDS]
        print(m,np.round(losses,4),round(np.mean(losses),4))


if __name__=="__main__":
    main()

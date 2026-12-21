"""Exploratory knockout diagnostics on consumed archives. No training or model selection."""
import csv,json
from research.coupled_train import load,control,dynamics,ROOT,torch,np,reference


def main():
    rows,x,s,z=load()
    ids=[j for j,r in enumerate(rows) if r["group"]=="Cosmos2421"]
    weights=json.loads((ROOT/"Cosmos2421.json").read_text())
    u=control(x[ids],weights)
    pts={}
    for label,cols in {"all":[],"phase":[0],"drag":[1,2,3,4],"scale":[1],"fast":[2],"slow":[3],"height":[4],"radial_normal":[5,6]}.items():
        v=u.clone()
        v[:,cols]=0
        pts[label]=dynamics(z[ids],v).numpy()
    a=[]
    for i,j in enumerate(ids):
        r=rows[j]
        q,sgp=reference(r)
        a.append(dict(id=r["id"],h=r["h"],sgp4=sgp,**{k:np.linalg.norm(p[i]-q) for k,p in pts.items()}))
    with (ROOT/"cosmos2421.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=a[0])
        w.writeheader()
        w.writerows(a)
    print(list(pts))
    for h in (1,3,7):
        print(h,np.median([[r[m] for m in pts] for r in a if r["h"]==h],0).round(2))


if __name__=="__main__":
    main()

"""Validation-only MSISE-00 and J5-J8 sensitivity without changing fitted weights."""
from functools import lru_cache
import pymsis
from research.dynamic_history import encode,weather
from research.dynamic_fit import ROOT,torch,np,load_model,read,positions,FAIL,save_csv

@lru_cache(None)
def msis00(day):
    w=weather()
    alt=np.arange(150,2151,50)
    i,j,k=np.indices((len(alt),3,4)).reshape(3,-1)
    avg=np.mean([w[str(day-a)][0] for a in range(1,82)])
    rho=pymsis.calculate(np.full(len(i),day).astype("datetime64[D]").astype("datetime64[s]"),
        90.*k,60.*(j-1),alt[i],f107s=np.full(len(i),w[str(day-1)][0]),
        f107as=np.full(len(i),avg),aps=np.full((len(i),7),w[str(day)][1]),
        version=0)[:,0].reshape(len(alt),12).astype(float).mean(-1)
    return np.log(rho)


if __name__=="__main__":
    torch.set_num_threads(1)
    data=[r for r in read(ROOT/"states-2024.json") if r["split"]=="validation"]
    nets=load_model()
    grav={(r["id"],r["h"]):r for r in read(ROOT/"gravity.json")}
    scores=[dict(id=r["id"],h=r["h"]) for r in data]
    for mode in ("standard","msis00","gravity"):
        inputs=[]
        for r in data:
            if mode=="gravity":
                r=grav[r["id"],r["h"]]
            inputs.append(encode(r,msis00) if mode=="msis00" else encode(r))
        valid=[r for r in inputs if r["p"] is not None]
        estimates=iter(positions(valid,nets))
        for s,r,z in zip(scores,data,inputs):
            s[mode]=float(np.linalg.norm(next(estimates)-r["truth"])) if z["p"] else FAIL
        for h in (7,30):
            a=[r[mode] for r in scores if r["h"]==h]
            print(mode,h,np.round([np.median(a),np.mean(a),np.quantile(a,.9)],2),flush=True)
    save_csv(ROOT/"ablation.csv",scores)

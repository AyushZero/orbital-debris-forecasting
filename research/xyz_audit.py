"""Replay the completed run and isolate learned speed and density corrections."""
from research.xyz_predict import (ROOT,OLD,read,lock,torch,np,Path,digest,weights,setup,propagate,enrich,FAIL,
                                  predict,ProcessPoolExecutor,DAY)
from research.high_energy import batches
from research.phase_study import save_csv
from research.dynamic_fit import load_model,positions
from functools import lru_cache
import csv

RUN=ROOT/"direct-full"
OUT=ROOT/"audit-full"


@torch.no_grad()
def one(job):
    r,x,stored=job
    args=setup(r)
    inp=torch.tensor(r["x"],dtype=torch.double)
    a=weights(RUN/"weights.json")(inp).numpy()
    pilot=weights(ROOT/"pilot-320/epoch-1.json")(inp).numpy()
    q=np.array(r["truth"])
    def err(p):
        return FAIL if p is None else float(np.linalg.norm(np.asarray(p)-q))
    out=dict(stored,cloud=r["cloud"],per=600+250*r["x"][0],dv=float(a[0]),drag_scale=float(np.exp(.45*a[1])))
    assert abs(err(r["sgp4"])-stored["sgp4"])<1e-7
    for name,z in (("speed",[a[0],0]),("density",[0,a[1]]),("pilot",pilot),("direct",a)):
        p=propagate(args,r,z)
        out[name]=err(p)
        if name=="direct":
            assert abs(stored[name]-out[name])<1e-6
            if p is not None:
                radial=q/np.linalg.norm(q)
                normal=np.cross(r["p"],r["u"])
                normal/=np.linalg.norm(normal)
                out.update(radial=float((p-q)@radial),along=float((p-q)@np.cross(normal,radial)),cross=float((p-q)@normal))
    assert x[-1,0]==r["origin"]
    [z]=predict(x,[r["days"]],RUN/"weights.json")
    out.update(deployed=err(z["direct"]),unified=err(z["unified"]),phase=err(z["phase"]))
    return out


def main():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    plan=read(RUN/"plan.json")
    assert all(digest(Path(p))==sha for p,sha in plan["files"].items())
    ck=torch.load(RUN/"resume.pt",map_location="cpu",weights_only=True)
    assert ck["done"]==plan["n"]==11870
    for k,w in weights(RUN/"weights.json").state_dict().items():
        assert torch.equal(w,ck["model"][k])
    results=read(RUN/"validation.json")
    idx={(r["year"],r["id"],r["h"]):r for r in results}
    assert len(idx)==len(results)==729
    jobs=[]
    for year,part,path in [(2022,"later",OLD.parent/"transfer-v3/solar-inputs.json"),(2024,"modern",OLD/"inputs-2024.json")]:
        tracks=batches([r for r in read(path) if r["split"]=="validation"])
        for r in read(OLD/(part+".json")):
            if r["split"]=="validation":
                jobs.append((enrich(r),tracks[r["id"]],idx[year,r["id"],r["h"]]))
    print("verified",ck["done"],len(jobs),len({j[0]["id"] for j in jobs}),flush=True)
    with ProcessPoolExecutor(5) as pool:
        scores=[]
        for i,r in enumerate(pool.map(one,jobs,chunksize=3),1):
            scores.append(r)
            if i%100==0:
                print(i,flush=True)
    lock(OUT/"scores.json",scores)
    save_csv(OUT/"scores.csv",scores)


if __name__=="__main__":
    main()

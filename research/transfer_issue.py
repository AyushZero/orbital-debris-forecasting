"""Apply immutable event splits before accessing new target labels."""
from functools import lru_cache
from pathlib import Path
from research.transfer_fit import ROOT,Orbit,augment,read,np,torch,OUT,DEST,lock,digest,FAIL,csv,save_csv
from research.aligned_fit import models,features
from research.arc_robust import shift


@lru_cache(None)
def nets(mode):
    if mode=="tail":
        return models(mode)
    result=[]
    for state in read(ROOT/(mode+".json")):
        net=Orbit()
        net.load_state_dict({k:torch.tensor(w,dtype=torch.double) for k,w in state.items()})
        result.append(net.eval())
    return result


def position(row,mode):
    if row["p"] is None or row["status"]!="ok":
        return None
    x=row["x"][:26] if mode=="tail" else row["x"]
    args=[torch.tensor([z],dtype=torch.double) for z in (x,row["days"],row["v"],row["a"])]
    s=float(shift(nets(mode),*args)[0])
    p=np.array(row["p"])
    phi=s/np.linalg.norm(p)
    return (p*np.cos(phi)+np.array(row["u"])*np.sin(phi)).tolist()


def issue():
    files=[ROOT/f for f in ("all.json","no07.json","no09.json","inputs.json","geometry.json","labels.json")]
    files.extend([Path(__file__),Path("research/transfer_fit.py"),DEST/"tail.json"])
    lock(ROOT/"freeze.json",dict(primary="all vs sgp4, each horizon and parent",penalty=FAIL,
                                 hashes={str(f):digest(f) for f in files}))
    forecasts=[]
    for r in read(ROOT/"geometry.json"):
        z=augment(r)
        forecasts.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],sgp4=r["sgp4"],
                              new=position(z,"all"),tail=position(z,"tail")))
    lock(ROOT/"issued.json",forecasts)
    print("issued",len(forecasts),flush=True)
    with (DEST/"validation.csv").open() as f:
        sgp={(r["id"],int(r["h"])):float(r["sgp4"]) for r in csv.DictReader(f)}
    scores=[]
    for r in read(OUT/"aligned.json"):
        z=augment(r)
        row=dict(id=r["id"],cloud=r["cloud"],h=r["h"],sgp4=sgp[r["id"],r["h"]])
        for k,mode in [("full","all"),("held","no07" if r["cloud"]=="fengyun" else "no09"),("tail","tail")]:
            p=position(z,mode)
            row[k]=FAIL if p is None else float(np.linalg.norm(np.array(p)-r["truth"]))
        scores.append(row)
    lock(ROOT/"validation.json",scores)
    for h in (7,30):
        for k in ("sgp4","tail","full","held"):
            a=[r[k] for r in scores if r["h"]==h]
            print(h,k,np.round([np.median(a),np.mean(a),np.quantile(a,.9)],2))


if __name__=="__main__":
    torch.set_num_threads(1)
    issue()

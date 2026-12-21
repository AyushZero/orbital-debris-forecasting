"""Unified energy/phase forecast and direct XYZ pilot for comparison."""
from functools import lru_cache
import argparse,json
from research.xyz_train import ROOT,PRIOR,OLD,read,lock,torch,np,model,setup,propagate,enrich,encode,xyz,FAIL,Path,digest
from research.high_energy import attach
from research.high_fit import load,positions
from research.cartesian_fit import nets
from research.dynamic_forecast import geometry
from research.cartesian_prepare import observed,Satrec,transform,reference,DAY
from concurrent.futures import ProcessPoolExecutor

@lru_cache(None)
def weights(path):
    net=model()
    net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in read(Path(path)).items()})
    return net.eval()


@lru_cache(None)
def specialist():
    return load()


@torch.no_grad()
def predict(x,days,path=None):
    path=path or ROOT/"pilot-320/epoch-1.json"
    x=np.asarray(x,dtype=float)
    records=geometry(x,days)
    z=encode(records[0])
    r=attach(z,x)
    alt=(r["y"][0]/(1+np.hypot(*r["y"][1:3]))-6378137)/1000
    blend=np.clip((alt-650)/50,0,1)
    # Blend along-track shifts before rotating; avoid averaging wrapped positions.
    def phase(group,n):
        X=torch.tensor([r["x"][:n]],dtype=torch.double)
        d=torch.tensor(days,dtype=torch.double)
        b=torch.tensor([r["base"]],dtype=torch.double)
        return torch.stack([net(X,d,b) for net in group]).mean(0).numpy()
    s=phase(nets(),41)
    unified=s if blend==0 else s*(1-blend)+phase(specialist(),61)*blend
    rec=dict(r,x=r["x"][:41])
    args=setup(rec)
    out=weights(path)(torch.tensor(rec["x"],dtype=torch.double)).numpy()
    results=[]
    for i,row in enumerate(records):
        p,u=np.array(row["p"]),np.array(row["u"])
        def rotate(shift):
            phi=shift/np.linalg.norm(p)
            return (p*np.cos(phi)+u*np.sin(phi)).tolist()
        def array(y):
            return None if y is None else y.tolist()
        results.append(dict(days=days[i],unified=rotate(unified[i]),phase=rotate(s[i]),
                       direct=array(propagate(args,dict(rec,days=days[i]),out)),prior_xyz=array(xyz(args,days[i]))))
    return results


def one(r):
    sats=[Satrec.twoline2rv(*pair) for pair in r["tle"]]
    x=transform([observed(s) for s in sats])[:,:7]
    hs=sorted(r["epochs"],key=int)
    days=[(r["epochs"][h]-r["origin"])/DAY for h in hs]
    results=predict(x,days)
    rows=[]
    for h,z in zip(hs,results):
        ref,code=reference(sats[-1],r["epochs"][h])
        rows.append(dict(**z,id=r["id"],cloud=r["cloud"],per=r["per"],year=r["year"],h=int(h),
                         sgp4=None if code else ref[:3].tolist()))
    return rows


def issue():
    records={}
    for y in (2022,2024):
        for r in read(ROOT/f"inputs-{y}.json"):
            if r["split"]=="external":
                records[r["id"]]=r
    seen={r["cloud"] for f in ("external","train","high-geometry") for r in read(PRIOR/(f+".json"))}
    assert seen.isdisjoint(r["cloud"] for r in records.values())
    paths=[Path(__file__),Path("research/xyz_train.py"),ROOT/"pilot-320/epoch-1.json",
           PRIOR/"weights.json",PRIOR/"high-weights.json",ROOT/"inputs-2022.json",ROOT/"inputs-2024.json"]
    lock(ROOT/"protocol.json",dict(primary="unified",secondary="direct",penalty=FAIL,files={str(p):digest(p) for p in paths}))
    print(len(records),len({r["cloud"] for r in records.values()}),flush=True)
    from research.dynamic_history import profile
    for day in {int(r["origin"]//DAY) for r in records.values()}:
        for j in range(1,16):
            profile(day-j)
    with ProcessPoolExecutor(4) as pool:
        rows=[r for batch in pool.map(one,records.values(),chunksize=2) for r in batch]
    lock(ROOT/"forecasts.json",rows)
    print(len(rows))


if __name__=="__main__":
    torch.set_num_threads(1)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",nargs="?",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    parser.add_argument("--weights",type=Path)
    parser.add_argument("--issue",action="store_true")
    args=parser.parse_args()
    if args.issue:
        issue()
    elif args.history:
        print(json.dumps(dict(frame="GCRS",units="km",forecasts=predict(read(args.history),args.days,args.weights)),allow_nan=False))
    else:
        parser.error("Provide a history or --issue")

"""Validation-only calibration of drag forcing, scale height and epoch motion."""
import csv
from itertools import product
import pymsis
from research.native_transfer import (ROOT as BASE, OLD, controls, propagate, features,
                                      coefficients, initial, decode, torch, np, R, time, json)
from research.unified_env import weather

ROOT=BASE.parent/"native-msis-v1"


def scale_height(pairs,s,*,daily=False):
    """Perigee density gradient averaged over four longitudes. Completed days only."""
    dates=np.array([time(p) for p in pairs],dtype="datetime64[s]")
    days=dates.astype("datetime64[D]").astype(int)
    gfz,_=weather()
    flux=np.array([gfz[k-1][0] for k in days])
    avg=np.array([np.mean([gfz[j][0] for j in range(k-81,k)]) for k in days])
    ap=np.array([np.mean(gfz[k-1][1:]) for k in days])
    i,_,e,w,_,_,a,_=s.numpy().T
    lat=np.degrees(np.arcsin(np.sin(i)*np.sin(w)))
    alt=R*(a*(1-e)-1)
    k,j,l=np.indices((len(s),2,4)).reshape(3,-1)
    density=pymsis.calculate(dates[k],90.*l-180,lat[k],alt[k]+20*j,
        f107s=flux[k],f107as=avg[k],aps=np.repeat(ap[k,None],7,axis=1),version=2.0)[:,0]
    rho=density.reshape(-1,2,4).astype(float).mean(-1)
    if not np.all(np.isfinite(rho)&(rho>0)) or np.any(rho[:,0]<=rho[:,1]):
        raise ValueError("Invalid atmospheric profile")
    height=s.new_tensor(20/np.log(rho[:,0]/rho[:,1])).clamp(20,100)
    if not daily:
        return height
    # Fixed perigee and persistent weather isolate calendar variation.
    k,j,l=np.indices((len(s),8,4)).reshape(3,-1)
    future=pymsis.calculate(dates[k]+(j+1)*np.timedelta64(1,"D"),90.*l-180,
        lat[k],alt[k],f107s=flux[k],f107as=avg[k],
        aps=np.repeat(ap[k,None],7,axis=1),version=2.0)[:,0]
    profile=future.reshape(-1,8,4).astype(float).mean(-1)
    if not np.all(np.isfinite(profile)&(profile>0)):
        raise ValueError("Invalid daily density")
    return height,s.new_tensor(np.log(np.column_stack((rho[:,0],profile))/rho[:,:1]))


def solve(s,d,x,u,mode,H,params,rates=None):
    mix,blend,velocity=params
    height=55+15*u[:,4].tanh()
    return propagate(s,d,x,u,mode,rates,atmosphere=height+mix*(H-height),
                     blend=blend,velocity=velocity)


def forecast(pairs,days,fold="combined"):
    x,s=features([pairs])
    if not days or any(not .5<=d<=7.5 for d in days) or not 155<=R*(s[0,6]*(1-s[0,2])-1)<300:
        raise ValueError("Expected 0.5–7.5 days and perigee from 155 to below 300 km")
    fit=json.loads((BASE/(fold+".json")).read_text())
    params=json.loads((ROOT/"settings.json").read_text())[fold]
    x,u=controls(x,fit)
    _,p,v,ok=solve(s.expand(len(days),-1),s.new_tensor(days),x.expand(len(days),-1),
                   u.expand(len(days),-1),fit["mode"],scale_height([pairs[-1]],s),params)
    return [dict(days=d,position_km=r if good else None,velocity_km_s=w if good else None,valid=good)
            for d,r,w,good in zip(days,p.tolist(),v.tolist(),ok.tolist())]


def objective(err,h):
    # Equal horizon weighting and an explicit penalty on very large errors.
    return np.mean([np.log1p([np.median(a),a.mean(),np.percentile(a,90),np.percentile(a,97)])
                    for a in (err[h==n] for n in (1,3,7))])


def run():
    from research.native_transfer_train import dataset,groups,FOLDS,reference
    torch.set_num_threads(1)
    ROOT.mkdir(exist_ok=True)
    rows,x,s,d=dataset()
    H=scale_height([r["pair"] for r in rows],s)
    print("height km",np.percentile(H,[5,50,95]))
    issued=[]
    settings={}
    validation=[]
    for fold in ["combined",*FOLDS]:
        fit=json.loads((BASE/(fold+".json")).read_text())
        _,val,test=groups(rows,fold)
        j=[r["j"] for r in val]
        q=decode(initial([r["target"] for r in val]))[0]
        h=np.array([r["h"] for r in val])
        X,u=controls(x[j],fit)
        rates=coefficients(s[j])
        losses={}
        for params in product((0,.25,.5,1),(0,.25,.5,1),(1,.5,0)):
            _,p,_,ok=solve(s[j],d[j],X,u,fit["mode"],H[j],params,rates)
            err=(p-q).norm(dim=1).numpy()
            err[~ok.numpy()]=20000
            losses[params]=objective(err,h)
            validation.append([fold,*params,losses[params]])
        best=min(losses,key=losses.get)
        settings[fold]=best
        print(fold,best,losses[(0,0,1)],losses[best],flush=True)
        j=[r["j"] for r in test]
        X,u=controls(x[j],fit)
        _,p,_,ok=solve(s[j],d[j],X,u,fit["mode"],H[j],best)
        issued.extend([fold,k,a if good else None] for k,a,good in zip(j,p.tolist(),ok.tolist()))
    (ROOT/"settings.json").write_text(json.dumps(settings))
    (ROOT/"issued.json").write_text(json.dumps(issued,allow_nan=False))
    with (ROOT/"validation.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["fold","msis","blend","velocity","loss"],*validation])
    with (BASE/"scores.csv").open() as f:
        scores=list(csv.DictReader(f))
    assert len(issued)==len(scores)
    for (fold,j,p),rec in zip(issued,scores):
        r=rows[j]
        assert (fold,r["id"],r["epoch"],r["h"])==(rec["fold"],rec["id"],rec["epoch"],int(rec["h"]))
        rec["calibrated"]=20000 if p is None else np.linalg.norm(np.subtract(reference(r)[0],p))
    with (ROOT/"scores.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=scores[0])
        writer.writeheader()
        writer.writerows(scores)
    for name in ["pooled","combined",*FOLDS]:
        for h in "137":
            a=np.array([[float(r[k]) for k in ("sgp4","unified","transfer","calibrated")]
                         for r in scores if r["h"]==h and (r["fold"]==name or name=="pooled" and r["fold"]!="combined")])
            print(name,h,len(a),np.median(a,0).round(2),a.mean(0).round(1),np.percentile(a,90,0).round(1))


if __name__=="__main__":
    run()

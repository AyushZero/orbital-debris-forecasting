"""Issue-time innovations from successive TLEs and physical weather features."""
from pathlib import Path
import json
from datetime import datetime,timedelta
from research.native_elements import initial,mean,coefficients,decode,torch,R
from research.unified_env import drivers
import numpy as np

ROOT=Path("results/native-v1")


def time(pair):
    y=int(pair[0][18:20])
    return datetime(1900+y if y>=57 else 2000+y,1,1)+timedelta(days=float(pair[0][20:32])-1)


def history(pairs):
    times=[time(p) for p in pairs]
    age=np.array([(times[-1]-t).total_seconds()/86400 for t in times])
    if len(pairs)<3 or len({p[0][2:7] for p in pairs})!=1 or np.any(np.diff(age)>=0) or not 7<=age[0]<=14.001:
        raise ValueError("Expected chronological 7-14 day history of one object")
    # Last eight distinct intervals. Reject near-duplicate epochs from velocity fitting.
    idx=[len(age)-1]
    for j in range(len(age)-2,-1,-1):
        if age[j]-age[idx[-1]]>=.06:
            idx.append(j)
        if len(idx)==9:
            break
    return [pairs[k] for k in reversed(idx)],age[idx[::-1]]


def build(histories):
    tracks=[history(h) for h in histories]
    flat=[p for track,_ in tracks for p in track]
    states=initial(flat)
    idx=np.cumsum([len(h) for h,_ in tracks])-1
    before=np.delete(np.arange(len(flat)),idx)
    dt=torch.tensor(np.concatenate([-np.diff(age) for _,age in tracks]),dtype=torch.double)
    p=states[before]
    rates=coefficients(p)
    prior=mean(p,dt,rates)
    after=states[before+1]
    r0=decode(prior)[0]
    r1,v1,_=decode(after)
    unit=v1/v1.norm(dim=1,keepdim=True)
    drift=((r1-r0)*unit).sum(1)/dt
    motion=(after[:,5]-prior[:,5])*1440*after[:,6]*R
    sat=states[idx]
    c=coefficients(sat)[7]
    nominal=1.5*sat[:,5]*c*1440**2*sat[:,6]*R
    out=[]
    start=0
    for j,(track,age) in enumerate(tracks):
        stop=idx[j]-j
        sl=slice(start,stop)
        start=stop
        i,O,e,w,M,n,a,b=sat[j].tolist()
        scale=1+abs(nominal[j].item())
        weights=np.exp(-age[1:]/2)
        weights/=weights.sum()
        extra=[]
        for vec in (drift[sl].numpy(),motion[sl].numpy()):
            z=vec/scale
            extra.extend(np.arcsinh([z[-1],np.median(z),weights@z,np.median(abs(z-np.median(z)))]))
        _,atm=drivers(track[-1])
        old=p[sl,7].numpy()
        change=(b-np.median(old))/(abs(b)+abs(np.median(old))+1.e-7)
        out.append([(a*(1-e)*R-R-250)/50,np.log1p(e*100),np.cos(i),np.arcsinh(b*1e4),
                    np.arcsinh(nominal[j].item()),change,age[-2],*extra,*atm])
    return torch.tensor(np.array(out),dtype=torch.double),sat


if __name__=="__main__":
    from research.raw_cv import collect
    from research.coupled_prepare import histories
    from research.adaptive_inventory import ROOT as ARCH,YEARS,read
    from research.unified_train import partition
    torch.set_num_threads(1)
    ROOT.mkdir(exist_ok=True)
    rows=collect()
    arcs=histories(rows)
    for folder,split in [(ARCH/"train","added"),(ARCH,"fresh")]:
        for year in YEARS:
            labels=read(folder/f"labels-{year}.json")
            for r in read(folder/f"arcs-{year}.json"):
                for h,t in r["targets"].items():
                    if int(h)>7:continue
                    arcs.append(r["tle"])
                    rows.append(dict(id=r["id"],group=r["event"],epoch=r["tle"][-1][0][18:32],
                        pair=r["tle"][-1],h=int(h),d=t-r["day"],target=labels[r["uid"]][h],source=split))
    for r,h in zip(rows,arcs):
        assert h[-1]==r["pair"] and r["id"]==r["target"][0][2:7]
    unique={h[-1][0]:h for h in arcs}
    index={key:i for i,key in enumerate(unique)}
    x,s=build(list(unique.values()))
    idx=[index[h[-1][0]] for h in arcs]
    print(len(rows),len(unique),x.shape,torch.isfinite(x).all(),flush=True)
    np.savez(ROOT/"prefix.npz",x=x[idx].numpy(),s=s[idx].numpy())
    (ROOT/"rows.json").write_text(json.dumps([{k:r[k] for k in ("group","id","epoch","h","pair","target","d")}|dict(source=r.get("source","original")) for r in rows]))

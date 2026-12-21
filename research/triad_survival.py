"""Date-level survival diagnostic, scored separately from position accuracy."""
from datetime import datetime,timedelta
import csv
from research.triad_fit import ROOT,YEARS,read,lock,np,torch,nn,save_csv,digest,Path
from research.triad_arcs import RAW,Satrec


def prefix(r):
    sat=[Satrec.twoline2rv(*p) for p in r["tle"]]
    last=sat[-1]
    age=np.array([last.jdsatepoch-z.jdsatepoch+last.jdsatepochF-z.jdsatepochF for z in sat])
    a=np.array([z.a*z.radiusearthkm for z in sat])
    w=np.exp(-age/5)
    decay=max(.001,((a-a[-1])*age*w).sum()/(age**2*w).sum())
    drag=np.array([z.bstar*1e4 for z in sat])
    deriv=last.ndot*1440**2*a[-1]
    prior=55/decay
    x=[(r["per"]-400)/150,last.ecco*30,np.cos(last.inclo),np.log(decay),
       *np.arcsinh([deriv,drag[-1],np.median(drag),np.std(drag)])]
    return x,np.log(prior)


def dated(rows):
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        dates={z["NORAD_CAT_ID"]:z["DECAY"] for z in csv.DictReader(f)}
    out=[]
    for r in rows:
        origin=datetime(r["year"],1,1)+timedelta(days=r["day"]-1)
        end=dates[r["id"]]
        x,prior=prefix(r)
        for h in (1,3,7,30):
            day=(origin+timedelta(days=h)).date()
            if end==str(day):
                continue
            out.append(dict(uid=r["uid"],id=r["id"],h=h,event=r["event"],per=r["per"],
                            x=x,prior=prior,decayed=int(bool(end) and end<str(day))))
    return out


def logits(net,rows):
    x=torch.tensor([r["x"] for r in rows],dtype=torch.double)
    time=torch.tensor([np.log(r["h"])-r["prior"] for r in rows],dtype=torch.double)
    delta,width=net(x).unbind(1)
    return (time-delta)/(.15+nn.functional.softplus(width))


def train():
    torch.set_num_threads(1)
    data=[r for y in YEARS for r in read(ROOT/f"arcs-{y}.json")]
    train=dated([r for r in data if r["split"]=="train"])
    torch.manual_seed(103)
    net=nn.Sequential(nn.Linear(8,16),nn.Tanh(),nn.Linear(16,2)).double()
    opt=torch.optim.AdamW(net.parameters(),lr=.015)
    y=torch.tensor([r["decayed"] for r in train],dtype=torch.double)
    for _ in range(150):
        opt.zero_grad()
        loss=nn.functional.binary_cross_entropy_with_logits(logits(net,train),y)
        loss.backward()
        opt.step()
    lock(ROOT/"survival-net.json",{k:v.tolist() for k,v in net.state_dict().items()})
    lock(ROOT/"survival-plan.json",dict(code=digest(Path(__file__)),model=digest(ROOT/"survival-net.json")))
    with torch.no_grad():
        for split in ("validation","test"):
            rows=dated([r for r in data if r["split"]==split])
            probs=logits(net,rows).sigmoid().tolist()
            scores=[dict(uid=r["uid"],h=r["h"],per=r["per"],event=r["event"],p=p,label=r["decayed"])
                    for r,p in zip(rows,probs)]
            save_csv(ROOT/(split+"-survival.csv"),scores)
            for h in (1,3,7,30):
                sub=[r for r in scores if r["h"]==h and r["per"]<445]
                p,y=[np.array([r[k] for r in sub]) for k in ("p","label")]
                print(split,h,len(y),sum(y),round(((p-y)**2).mean(),4),round(y.mean(),4),round(p.mean(),4))


if __name__=="__main__":
    train()

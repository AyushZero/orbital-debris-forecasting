"""Weather-conditioned effective drag and cross-event phase prediction."""
import csv
from collections import Counter
from functools import lru_cache
import pymsis
from research.aligned_fit import DEST,OUT,features,torch,np,nn,read,pack,distance,save_csv,CLEAN,FAIL
from research.full_train import lock,digest
from research.transfer_inventory import ROOT
from research.arc_motion import DAY,R,MU


@lru_cache(1)
def weather():
    return read(CLEAN/"weather.json")


@lru_cache(512)
def atm(day):
    w=weather()
    # Mean density by UTC day from a fixed latitude/local-time quadrature.
    days=np.arange(day-15,day)
    alt=np.arange(150,2151,50)
    i,j,k,l=np.indices((15,len(alt),3,4)).reshape(4,-1)
    flux=np.array([w[str(n-1)][0] for n in days])
    avg=np.array([np.mean([w[str(n-a)][0] for a in range(1,82)]) for n in days])
    ap=np.array([w[str(n)][1] for n in days])
    rho=pymsis.calculate(days[i].astype("datetime64[D]").astype("datetime64[s]"),
        90.*l,60.*(k-1),alt[j],f107s=flux[i],f107as=avg[i],aps=np.repeat(ap[i,None],7,axis=1),
        version=2.0)[:,0].reshape(15,len(alt),12).astype(float).mean(-1)
    return alt,np.log(rho)


def augment(r):
    r=features(r,weather())
    day=int(r["origin"]//DAY)
    alt,profiles=atm(day)
    p,f,g=r["y"][:3]
    e=np.hypot(f,g)
    a=p/(1-e*e)
    w=1-e*np.cos(2*np.pi*np.arange(32)/32)
    heights=(a*w-R)/1000
    # Time weighted average of density times squared orbital speed.
    rv=np.array([np.mean(np.exp(np.interp(heights,alt,z))*MU/a*(2-w)) for z in profiles])
    t=np.array(r["t"])
    # Fit s(t)=v*t + 2*c*integral[(u-t)*density(u) du] for negative t.
    lo=np.maximum(t[:,None],np.arange(-15,0)-r["origin"]%DAY/DAY)
    hi=np.maximum(lo,np.arange(-14,1)-r["origin"]%DAY/DAY)
    curve=((hi-t[:,None])**2-(lo-t[:,None])**2)@(rv/rv.mean())
    # Origin UTC day uses last completed day's density.
    curve+=np.minimum(-t,r["origin"]%DAY/DAY)**2*rv[-1]/rv.mean()
    # For a partial current day the integration kernel is referenced to t.
    last=np.maximum(t,-r["origin"]%DAY/DAY)
    curve+=((-t)**2-(last-t)**2-np.minimum(-t,r["origin"]%DAY/DAY)**2)*rv[-1]/rv.mean()
    v,c=np.linalg.lstsq(np.column_stack([t,curve]),r["res"],rcond=None)[0]
    inv=max(0.,c)*1000/(.75*DAY**2*rv.mean())
    extra=[np.arcsinh(v-r["v"]),np.arcsinh((c-r["a"])*10),np.log1p(inv*10),
           np.log(rv[-1]/rv.mean()),np.std(rv)/rv.mean(),np.log(rv.mean()*1e6)]
    # Use relative weather, remove absolute activity and sample count as event proxies.
    r["x"][3]=0.
    r["x"][18]=0.
    r["x"]+=np.clip(extra,-5,5).tolist()
    r["effective_cd_area_mass"]=inv
    return r


class Orbit(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(32,24),nn.Tanh(),nn.Linear(24,12),nn.Tanh(),nn.Linear(12,4))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)
        self.double()

    def forward(self,x,d,v,a):
        dv,da,decay,tr=self.net(x).tanh().unbind(1)
        # s'' has constant, linearly growing and exponentially decaying terms.
        scale=.06+.4*a.abs().clamp(max=12)
        adapt=.5*(torch.sinh(x[:,26]).clamp(-4,4)*d+torch.sinh(x[:,27]).clamp(-10,10)*d*d/10)
        return (v+dv*2)*d+(a+da*scale)*d*d+decay*scale*d**3/60+tr*scale*6*(d+3*torch.expm1(-d/3))+adapt


def fit(rows,seed):
    torch.manual_seed(seed)
    net=Orbit()
    opt=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.03)
    x,d,v,a,p,u,q=pack(rows)
    counts=Counter(r["id"] for r in rows)
    clouds=Counter(r["cloud"] for r in rows)
    wt=torch.tensor([1/counts[r["id"]]/clouds[r["cloud"]]**.35 for r in rows],dtype=torch.double)
    wt/=wt.mean()
    rng=np.random.default_rng(seed)
    for _ in range(40):
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            err=distance(net(x[i],d[i],v[i],a[i]),p[i],u[i],q[i])
            loss=torch.log1p(err.square())+.09*err/d[i]**1.5
            (loss*wt[i]).mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


def train():
    rows=[augment(r) for r in read(DEST/"train.json") if r["p"] and r["status"]=="ok"]
    assert all(r["split"]=="train" for r in rows)
    print("prepared",len(rows),flush=True)
    # Both parents from the 2009 collision must be excluded together.
    for name,excluded in [("all",set()),("no07",{"fengyun"}),("no09",{"iridium","cosmos2251"})]:
        subset=[r for r in rows if r["cloud"] not in excluded]
        nets=[fit(subset,seed) for seed in (51,52,53)]
        lock(ROOT/(name+".json"),[{k:w.tolist() for k,w in net.state_dict().items()} for net in nets])
        print(name,len(subset),flush=True)


if __name__=="__main__":
    torch.set_num_threads(1)
    train()

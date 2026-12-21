"""Direct Cartesian training pilot. Differentiate final positions through the RK4 solves
by central differences in the two learned physical controls. Training targets use raw elements.
"""
import argparse,csv,time
from research.adaptive_ode import ROOT,torch,nn,np,tensor,controls,json
from research.coupled_cartesian import solve,drivers,bodies,zonals,J2,DAY,integrate
from research.coupled_train import load,partition,target,reference
from research.coupled_prepare import histories
from research.raw_orbit import elements


def drift(pairs):
    # Estimate local phase rate from historical mean longitude. Remove secular apsidal motion.
    z=np.array([elements(pair) for pair in pairs])
    t,i,O,e,w,M,n,c,_=z[-1]
    age=t-z[:-1,0]
    a=(398600.8/(n/DAY)**2)**(1/3)
    dw=.75*J2*(6378.135/(a*(1-e*e)))**2*n*(5*np.cos(i)**2-1)
    # Composite trapezoidal integral of historical mean motion.
    times=z[:,0]
    increments=np.diff(times)*(.5*(z[1:,6]+z[:-1,6])+dw)
    res=np.angle(np.exp(1j*(M+w-z[:-1,4]-z[:-1,5]-np.cumsum(increments[::-1])[::-1])))
    rate=res*a/age
    weights=np.exp(-(age-age[-1])/2)
    return float(np.clip(np.average(rate,weights=weights/np.hypot(1,rate/3)),-3,3))


def initial(group,x,s):
    u=controls(x,s,json.loads((ROOT/"model.json").read_text()))
    ts=np.array([drivers(r["pair"])[0] for r in group])
    eph=np.array(bodies((ts[:,None]+np.arange(34)*3600).ravel())).reshape(2,len(ts),34,3)
    coeff=np.array([0,0,J2,*[zonals()[j] for j in range(3,9)]])
    def at(t):
        st=s.clone()
        st[:,8]=t
        return integrate(st,u[:,:5]).numpy()
    p=at(0.)
    v=at(.5/DAY)-at(-.5/DAY)
    ref=at(2*np.pi/s[:,5])
    jobs=[]
    for j,pairs in enumerate(histories(group)):
        state=s[j].numpy().copy()
        force=u[j].tanh().numpy()
        # Normalize exponential drag over one orbit at the initial eccentricity.
        state[6]/=np.i0(state[7]*state[2]/(55+15*force[4]))
        params=(state,force,np.ascontiguousarray(eph[:,j]),coeff)
        period=DAY*2*np.pi/state[5]
        y=np.r_[p[j],v[j]]
        tan=v[j]-(v[j]@p[j])*p[j]/(p[j]@p[j])
        tan/=np.linalg.norm(tan)
        for _ in range(2):
            residual=solve(y,period,20.,*params)[:3]-ref[j]
            y[3:]+=tan*(residual@tan)/(3*period)
        # Linearized Kepler along-track response to a tangential velocity increment.
        prior=-tan*drift(pairs)/(3*DAY)
        jobs.append((y,prior,tan,state[8]*DAY,params))
    return jobs


def endpoint(job,z,history=True):
    y,prior,tan,d,(s,u,b,j)=job
    init=y.copy()
    init[3:]+=prior*history+tan*z[0]*.00002
    state=s.copy()
    state[6]*=np.exp(.12*z[1])
    return solve(init,d,20.,state,u,b,j)[:3]


def gradient(job,z,q,eps=.001):
    # Keep the complete force law and re-integrate both sides of every perturbation.
    def loss(ctrl):
        dist=np.linalg.norm(endpoint(job,ctrl)-q)
        return np.log1p(dist if np.isfinite(dist) else 20000.)
    return [(loss(z+e)-loss(z-e))/(2*eps) for e in np.eye(2)*eps]


def main(limit,epochs):
    torch.set_num_threads(1)
    rows,x,_,s=load()
    fit,val,_=partition(rows,"combined")
    def eligible(group):
        return [r for r in group if r["h"]==1 and r["state"][2]<.005]
    train=eligible(fit)
    rng=np.random.default_rng(79)
    train=[train[i] for i in rng.permutation(len(train))[:limit]]
    check=eligible(val)
    batch=train+check
    idx=[r["j"] for r in batch]
    X=x[idx]
    jobs=initial(batch,X,s[idx])
    n=len(train)
    y=integrate(tensor([target(r["target"]) for r in train]),torch.zeros(n,5)).numpy()
    mu,sd=X[:n].mean(0),X[:n].std(0).clamp(min=.01)
    X=((X-mu)/sd).clamp(-4,4)
    torch.manual_seed(79)
    net=nn.Sequential(nn.Linear(X.shape[1],12),nn.Tanh(),nn.Linear(12,2),nn.Tanh()).double()
    nn.init.zeros_(net[2].weight)
    nn.init.zeros_(net[2].bias)
    opt=torch.optim.AdamW(net.parameters(),lr=.015)
    print(n,len(check),flush=True)
    for epoch in range(epochs):
        start=time.perf_counter()
        for ids in np.array_split(rng.permutation(n),max(1,n//24)):
            opt.zero_grad()
            z=net(X[ids])
            grad=tensor([gradient(jobs[i],v,y[i]) for i,v in zip(ids,z.detach().numpy())])
            z.backward(grad/len(ids))
            opt.step()
        print(epoch+1,round(time.perf_counter()-start,2),flush=True)
    stem=f"cartesian-{n}-{epochs}"
    (ROOT/(stem+".json")).write_text(json.dumps(dict(mu=mu.tolist(),sd=sd.tolist(),net={k:v.tolist() for k,v in net.state_dict().items()})))
    values=[]
    for r,job,z in zip(check,jobs[n:],net(X[n:]).detach().numpy()):
        truth,sgp=reference(r)
        err=[]
        for v,h in ((np.zeros(2),False),(np.zeros(2),True),(z,True)):
            p=endpoint(job,v,h)
            err.append(np.linalg.norm(p-truth) if np.isfinite(p).all() else 20000.)
        values.append([r["id"],r["epoch"],sgp,*err])
    with (ROOT/(stem+".csv")).open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["id","epoch","sgp4","normalized","history","trained"])
        w.writerows(values)
    e=np.array([v[2:] for v in values])
    print("median mean failures",np.median(e,0),e.mean(0),(e==20000).sum(0))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit",type=int,default=48)
    parser.add_argument("--epochs",type=int,default=2)
    args=parser.parse_args()
    main(args.limit,args.epochs)

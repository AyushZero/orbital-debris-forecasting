"""Full Cartesian RK4 pilot with frozen neural coefficients learned in averaged dynamics.
No future observations. Use one revolution of model self-consistency to fit initial speed.
"""
import csv
from numba import njit
from research.coupled_train import load,partition,ROOT,control,json,torch,np,reference
from research.unified_env import drivers,bodies,zonals,DAY
from research.unified_ode import integrate,R,MU,J2,tensor


@njit(cache=True)
def rhs(t,y,s,u,ephem,J):
    r=y[:3]
    v=y[3:]
    radius=np.linalg.norm(r)
    er=r/radius
    en=np.cross(r,v)
    en/=np.linalg.norm(en)
    et=np.cross(en,er)
    a=-MU/radius**2*er
    z=er[2]
    prev,cur,dp,dc=1.,z,0.,1.
    for l in range(2,9):
        prev,cur=cur,((2*l-1)*z*cur-(l-1)*prev)/l
        dp,dc=dc,((2*l-1)*(prev+z*dc)-(l-1)*dp)/l
        k=J[l]*MU/radius**2*(R/radius)**l
        a+=k*((l+1)*cur+z*dc)*er
        a[2]-=k*dc
    hour=int(t/3600)
    alpha=t/3600-hour
    for m in range(2):
        b=(1-alpha)*ephem[m,hour]+alpha*ephem[m,hour+1]
        delta=b-r
        mu=1.32712440018e11 if m==0 else 4902.8
        a+=mu*(delta/np.linalg.norm(delta)**3-b/np.linalg.norm(b)**3)
        if m==0:
            along=r@b/np.linalg.norm(b)
            if along>=0 or radius**2-along**2>R**2:
                a-=4.56e-9*1.3*.01*149597870.7**2*delta/np.linalg.norm(delta)**3
    i,O,e,w,M,n,c,axis=s[:8]
    d=t/DAY
    g=u[1]*.35-.4*u[2]*np.expm1(-d/1.2)-.5*u[3]*np.expm1(-d/6)
    H=55+15*u[4]
    rel=v.copy()
    rel[0]+=7.292115e-5*r[1]
    rel[1]-=7.292115e-5*r[0]
    speed=np.sqrt(MU/axis)
    # Calibration normalized by initial circular energy loss. Restrict pilot to e<.005.
    density=np.exp(min(1.2,(axis-radius)/H))
    a-=2*axis*c/(3*DAY**2)*np.exp(g)*density*rel/np.linalg.norm(rel)
    sn=np.sqrt(max(1e-10,1-en[2]**2))
    su,cu=er[2]/sn,et[2]/sn
    a+=2*speed/DAY*(8e-5*u[5]*(su*np.cos(w)-cu*np.sin(w))*er+2e-5*u[6]*cu*en)
    return np.concatenate((v,a))


@njit(cache=True)
def solve(y,seconds,step,s,u,b,j):
    t=0.
    while t<seconds:
        h=min(step,seconds-t)
        k=rhs(t,y,s,u,b,j)
        l=rhs(t+h/2,y+k*h/2,s,u,b,j)
        m=rhs(t+h/2,y+l*h/2,s,u,b,j)
        q=rhs(t+h,y+m*h,s,u,b,j)
        y=y+h/6*(k+2*l+2*m+q)
        t+=h
        if np.linalg.norm(y[:3])<R+90:
            return np.full(6,np.nan)
    return y


def main():
    rows,x,_,z=load()
    _,val,_=partition(rows,"combined")
    group=[r for r in val if r["h"]==1 and r["state"][2]<.005]
    idx=[r["j"] for r in group]
    s=z[idx].clone()
    u=control(x[idx],json.loads((ROOT/"combined.json").read_text()))
    times=np.array([drivers(r["pair"])[0] for r in group])
    eph=np.array(bodies((times[:,None]+np.arange(34)*3600).ravel())).reshape(2,len(idx),34,3)
    coeff=np.array([0,0,J2,*[zonals()[j] for j in range(3,9)]])
    def at(t):
        local=s.clone()
        local[:,8]=t
        return integrate(local,u[:,:5]).numpy()
    p=at(0.)
    v=(at(.5/DAY)-at(-.5/DAY))
    ref=at(2*np.pi/s[:,5])
    out=[]
    for j,r in enumerate(group):
        params=(s[j].numpy(),u[j].tanh().numpy(),np.ascontiguousarray(eph[:,j]),coeff)
        period=DAY*2*np.pi/s[j,5].item()
        y=np.r_[p[j],v[j]]
        direction=v[j]/np.linalg.norm(v[j])
        tan=direction-(direction@p[j])*p[j]/(p[j]@p[j])
        tan/=np.linalg.norm(tan)
        for _ in range(2):
            error=solve(y,period,20.,*params)[:3]-ref[j]
            y[3:]+=tan*(error@tan)/(3*period)
        truth,sgp=reference(r)
        values=[]
        for step in (20.,10.):
            a=solve(y,r["d"]*DAY,step,*params)[:3]
            values.append(float(np.linalg.norm(a-truth)) if np.isfinite(a).all() else 20000.)
        out.append((r["id"],r["epoch"],sgp,*values))
    with (ROOT/"cartesian.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["id","epoch","sgp4","step20","step10"])
        w.writerows(out)
    e=np.array([r[2:] for r in out])
    print(len(e),np.median(e,0),np.median(abs(e[:,1]-e[:,2])),sum(e[:,2]==20000))


if __name__=="__main__":
    main()

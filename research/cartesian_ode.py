"""Direct Cartesian 3-D dynamics. SI units, axes fixed at the origin's celestial pole."""
from functools import lru_cache
import erfa
from astropy.time import Time
from numba import njit
from scipy.integrate._ivp.rk import DOP853
from research.cartesian_fit import ROOT,OLD,torch,np,read,lock,DAY,nets,profile,enrich,encode,positions,load_model,FAIL
from research.dynamic_gravity import zonals,state,R,MU,env
from research.arc_motion import CLEAN
from research.compiled_orbit import J2

A,B,C=[np.ascontiguousarray(a) for a in (DOP853.A,DOP853.B,DOP853.C)]


@njit(cache=True)
def derivative(t,y,body,J,logrho,params,scale):
    x,y1,z,vx,vy,vz=y
    r=np.sqrt(x*x+y1*y1+z*z)
    u=z/r
    a=-MU/r**2
    lat=0.
    prev,cur=1.,u
    dp,dc=0.,1.
    for n in range(2,9):
        prev,cur=cur,((2*n-1)*u*cur-(n-1)*prev)/n
        dp,dc=dc,((2*n-1)*(prev+u*dc)-(n-1)*dp)/n
        strength=J[n]*MU/r**2*(R/r)**n
        a+=strength*(n+1)*cur
        lat-=strength*dc
    a=(a-u*lat)/r
    X,Y,Z=x*a,y1*a,z*a+lat
    hour=int(t/3600)
    f=t/3600-hour
    for j in (0,3):
        xx=body[hour,j]*(1-f)+body[hour+1,j]*f
        yy=body[hour,j+1]*(1-f)+body[hour+1,j+1]*f
        zz=body[hour,j+2]*(1-f)+body[hour+1,j+2]*f
        dx,dy,dz=xx-x,yy-y1,zz-z
        mu=1.32712440018e20 if j==0 else 4.90487e12
        b=mu/(xx*xx+yy*yy+zz*zz)**1.5
        c=mu/(dx*dx+dy*dy+dz*dz)**1.5
        X+=c*dx-b*xx
        Y+=c*dy-b*yy
        Z+=c*dz-b*zz
    h=min(40.,max(0.,((r-R)/1000-150)/50))
    i=min(39,int(h))
    rho=np.exp(logrho[i]+(h-i)*(logrho[i+1]-logrho[i]))
    d=t/DAY
    # Neural effective inverse ballistic coefficient and causal density response.
    eff=0.
    for k in range(len(params)):
        beta,bias,trans,slow,tau,ratio=params[k]
        eff+=beta*np.exp(bias+trans*(1-np.exp(-d/3))+slow*(1-np.exp(-d/20)))*(1+(ratio-1)*np.exp(-d/tau))
    ux,uy=vx+7.292115e-5*y1,vy-7.292115e-5*x
    drag=.5*rho*scale*eff/len(params)*np.sqrt(ux*ux+uy*uy+vz*vz)
    return np.array((vx,vy,vz,X-drag*ux,Y-drag*uy,Z-drag*vz))


@njit(cache=True)
def integrate(y,end,step,body,J,logrho,params,scale):
    K=np.zeros((12,6))
    for i in range(int(np.ceil(end/step))):
        t=i*step
        dt=min(step,end-t)
        for j in range(12):
            z=y.copy()
            for k in range(j):
                for m in range(6):
                    z[m]+=dt*A[j,k]*K[k,m]
            K[j]=derivative(t+C[j]*dt,z,body,J,logrho,params,scale)
        y=y.copy()
        for j in range(12):
            for m in range(6):
                y[m]+=dt*B[j]*K[j,m]
        if not (R+120000)**2<y[0]**2+y[1]**2+y[2]**2<=(R+4000000)**2:
            raise ArithmeticError("Outside LEO solver domain")
    return y


@torch.no_grad()
def setup(r):
    x=torch.tensor(r["x"],dtype=torch.double)
    theta=np.stack([net.head(x).tanh().numpy() for net in nets()])
    s,v,c,rate,axis,speed=r["base"]
    drift=v+theta[:,0].mean()*(1.5+3*min(c,15))
    epoch=Time(r["origin"],format="unix").tt
    rot=erfa.c2i06a(epoch.jd1,epoch.jd2)
    bodies=env(r["origin"])[0]
    body=(bodies.reshape(-1,3)@rot.T).reshape(-1,6).copy()
    J=zonals()
    J[2:5]=[J2,-2.53215306e-6,-1.61098761e-6]
    day=int(r["origin"]//DAY)
    logprofiles=np.stack([profile(i) for i in range(day-15,day)])
    logrho=np.log(np.mean(np.exp(logprofiles),axis=0))
    z=np.array(r["y"])
    # Keplerian first variation of mean motion about the last Cartesian state.
    z[0]*=1-2*drift/(3*speed)
    z[5]+=s/axis
    initial=state(z)
    cosi=(1-z[3]**2-z[4]**2)/(1+z[3]**2+z[4]**2)
    factor=(1-7.292115e-5*axis*cosi/(speed/DAY))**2
    params=np.array([[r["inv"]/factor,1.2*b,t,l,3*np.exp(w),rate] for _,b,t,l,w in theta])
    return rot,initial,body,J,logrho,params


def xyz(setup_args,d,scale=1.,step=120.):
    rot,y,*args=setup_args
    try:
        return integrate(y,d*DAY,step,*args,scale)[:3]@rot/1000
    except ArithmeticError:
        return None


if __name__=="__main__":
    torch.set_num_threads(1)
    val={(r["id"],r["h"]):r for r in read(OLD/"modern.json") if r["split"]=="validation"}
    rows=[enrich(encode(r)) for r in read(OLD/"gravity.json")]
    results=[]
    for i,(r,p) in enumerate(zip(rows,positions(rows,nets()))):
        w=val[r["id"],r["h"]]
        q=np.array(w["truth"])
        args=setup(r)
        pos=xyz(args,r["days"])
        err=FAIL if pos is None else float(np.linalg.norm(pos-q))
        if i%40==0 and pos is not None:
            print(i,"step check km",np.linalg.norm(xyz(args,r["days"],step=60.)-pos),flush=True)
        results.append(dict(id=r["id"],h=r["h"],cart=err,phase=float(np.linalg.norm(p-q)),
                        sgp4=float(np.linalg.norm(np.array(w["sgp4"])-q))))
    lock(ROOT/"validation.json",results)
    for h in (7,30):
        for m in ("cart","phase","sgp4"):
            e=np.array([r[m] for r in results if r["h"]==h])
            print(h,m,np.median(e),np.mean(e),np.quantile(e,.9),sum(e==FAIL))

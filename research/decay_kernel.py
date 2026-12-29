"""Experimental survival-only model. Units km and days. No simulator dependency.

Recompute orbit-averaged forcing using frozen development density multipliers.
The angular state is intentionally absent. Only the first mean-perigee
threshold bracket is estimated, never a physical impact time.
"""
import numpy as np
from numba import njit
from research.cloud_density import CD,R


@njit(cache=True)
def rates(a,e,cosi,cosE,logrho,area,weights):
    hp=a*(1-e)-R
    log_scale=0.
    for net in weights:
        z=net[-1,0]
        for k in range(len(net)-1):
            z+=net[k,2]*np.tanh(net[k,0]*hp+net[k,1])
        log_scale+=.4*np.tanh(z)
    if len(weights):
        log_scale/=len(weights)
    v=np.sqrt(398600.8/a)*1000.
    rot=7.292115e-5*a*1000*cosi/v
    angular=rot*np.sqrt(1-e*e)
    c=b=0.
    for x in cosE:
        u=e*x
        grid=min(len(logrho)-1.,max(0.,(a*(1-u)-R-100.)/25.))
        j=min(int(grid),len(logrho)-2)
        rho=np.exp(logrho[j]+(grid-j)*(logrho[j+1]-logrho[j]))
        speed=np.sqrt(max(0.,(1+u)/(1-u)-2*angular+(rot*(1-u))**2))
        power=rho*speed*(1+u-angular*(1-u))
        c+=power
        b+=power*x
    factor=CD*area*v*86400*np.exp(log_scale)/len(cosE)
    return .5*c*factor,max(0.,b)*factor


@njit(cache=True)
def forecast(state,days,steps,starts,frac,profiles,cosE,areas,taus,initial,weights,mode):
    # mode 0 legacy absolute rates, 1 multiplicative memory, 2 instantaneous.
    if mode<0 or mode>2 or steps<=0:
        raise ValueError('Invalid step count or memory')
    n=len(state)
    if (state.shape[1]<7 or profiles.shape[1]<2 or len(cosE)==0 or
        weights.shape[1]==0 or weights.shape[2]<2 or weights.shape[3]!=3 or
        len(days)!=n or len(starts)!=n or len(frac)!=n or len(areas)!=n or
        len(taus)!=n or len(initial)!=n or len(weights)!=n):
        raise ValueError('Inconsistent array dimensions')
    out=np.empty((n,4))
    for r in range(n):
        a=state[r,6]*R
        e=state[r,2]
        cosi=np.cos(state[r,0])
        dt=days[r]/steps
        j=starts[r]
        if (not np.isfinite(a+e+cosi+dt+taus[r]+areas[r]+initial[r]+frac[r])
            or a<=0 or not 0<=e<1 or not 0<=frac[r]<1 or dt<=0 or taus[r]<=0 or areas[r]<=0
            or initial[r]<0 or j<0 or j+int(frac[r]+days[r])>=len(profiles)):
            raise ValueError('Invalid forecast inputs or calendar')
        c0,b0=rates(a,e,cosi,cosE,profiles[j],areas[r],weights[r])
        ratio=initial[r]/max(1e-20,c0)
        C=initial[r]
        D=b0*ratio
        if mode==2:
            C,D=c0,b0
        blend=-np.expm1(-dt/taus[r])
        avg=1-blend*taus[r]/dt
        exited=0. if a*(1-e)<=R+100 else np.inf
        for k in range(steps):
            if np.isfinite(exited):break
            am=a*np.exp(-dt*C)
            em=max(0.,e-.5*dt*D)
            if am*(1-em)<=R+100:
                exited=(k+.5)*dt
                break
            day=j+int(frac[r]+dt*(k+.5))
            c,b=rates(am,em,cosi,cosE,profiles[day],areas[r],weights[r])
            if mode==0:
                cm,dm=C+avg*(c-C),D+avg*(b-D)
                C,D=C+blend*(c-C),D+blend*(b-D)
            elif mode==1:
                scale=ratio+avg*(1-ratio)
                cm,dm=c*scale,b*scale
                ratio+=blend*(1-ratio)
                C,D=c*ratio,b*ratio
            else:
                cm,dm=c,b
                C,D=c,b
            a*=np.exp(-2*dt*cm)
            e=max(0.,e-dt*dm)
            if not np.isfinite(a+e+C+D):raise ArithmeticError('Nonfinite drag state')
            if a*(1-e)<=R+100:exited=(k+1)*dt
        out[r,0]=exited
        out[r,1]=a*(1-e)-R if not np.isfinite(exited) else np.nan
        out[r,2]=c0
        out[r,3]=a-R if not np.isfinite(exited) else np.nan
    return out

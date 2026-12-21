"""Near-Earth WGS72 mean elements and TEME reconstruction in float64.
Equations from Vallado, Crawford, Hujsak & Kelso, AIAA 2006-6753 and STR#3.
No external propagation calls. Internal time in minutes, distances in Earth radii.
"""
from math import pi,sqrt
import torch
from research.raw_orbit import elements

R=6378.135
K=60*sqrt(398600.8/R**3)
J=.001082616
L=-.00000253881/J
J4=-.00000165597
TAU=2*pi


def initial(pairs):
    q=torch.tensor([elements(p) for p in pairs],dtype=torch.double)
    _,i,O,e,w,M,n,_,b=q.T
    n=n/1440
    c=i.cos()
    B=1-e*e
    a0=(K/n)**(2/3)
    j=.75*J*(3*c*c-1)/B**1.5
    h=j/a0**2
    a1=a0*(1-h/3-h**2-134*h**3/81)
    n=n/(1+j/a1**2)
    if (TAU/n>=225).any():
        raise ValueError("Deep-space branch outside near-Earth study")
    a=(K/n)**(2/3)
    return torch.stack([i,O,e,w,M,n,a,b],1)


def coefficients(state):
    i,O,e,w,M,n,a,b=state.T
    c=i.cos()
    z=c*c
    B=1-e*e
    P=(a*B)**-2
    h=(a*(1-e)-1)*R
    shell=(h-78).clamp(20,78)
    inv=1/(a-1-shell/R)
    eta=a*e*inv
    E=eta**2
    D=(1-E).abs()
    Q=((120-shell)*inv/R)**4
    F=Q/D**3.5
    k=3*z-1
    C=b*n*F*(a*(1+1.5*E+e*eta*(4+E))+.375*J*inv*k*(8+3*E*(8+E))/D)
    C4=2*n*F*a*B*(eta*(2+.5*E)+e*(.5+2*E)-J*inv/(a*D)*(
        -3*k*(1-2*e*eta+E*(1.5-.5*e*eta))+.75*(1-z)*(2*E-e*eta*(1+E))*(2*w).cos()))
    C5=2*F*a*B*(1+2.75*(E+e*eta)+e*eta*E)
    active=(h>=220).double()
    large=(e>.0001).double()
    exchange=-2*Q*inv*L*n*i.sin()*b*w.cos()*large/e.clamp(min=1e-6)
    anomaly=-2*Q*b*large/(3*(e*eta).clamp(min=1e-12))
    H=1.5*J*P*n
    G=.5*H*J*P
    U=-.46875*J4*P*P*n
    md=n+B.sqrt()*(.5*H*k+G*(13-78*z+137*z*z)/16)
    wd=.5*H*(5*z-1)+G*(7-114*z+395*z*z)/16+U*(3-36*z+49*z*z)
    od=c*(-H+.5*G*(4-19*z)+2*U*(3-7*z))
    d2=4*a*inv*C*C
    d3=(17*a+1+shell/R)*d2*inv*C/3
    d4=d2*inv**2*C*C*a*(221*a+31*(1+shell/R))/6
    return md,wd,od,-3.5*B*H*c*C,eta,exchange,anomaly,C,C4*b,C5*b,active,d2,d3,d4


def mean(state,days,rates,flow=None):
    i,O,e,w,M,n,a,b=state.T
    md,wd,od,node,eta,ex,an,C,A,B,on,d2,d3,d4=rates
    t=days*1440
    m=M+md*t
    shift=on*(ex*t+an*((1+eta*m.cos())**3-(1+eta*M.cos())**3))
    decay=C*t+on*t**2*(d2+t*(d3+t*d4))
    # Time integral of the fourth-order expansion of (1-decay)^(-3).
    l3=d2+2*C*C
    l4=(3*d3+12*C*d2+10*C**3)/4
    l5=(3*d4+12*C*d3+6*d2*d2+30*C*C*d2+15*C**4)/5
    phase=n*t*t*(1.5*C+on*t*(l3+t*(l4+t*l5)))
    ecc=e-A*t-on*B*((m+shift).sin()-M.sin())
    inc=i
    arg=w+wd*t-shift
    asc=O+od*t+node*t*t
    if flow is not None:
        dn,dm,di,dO,dw,de=flow
        decay=decay+dn/(3*n)
        phase=phase+dm
        inc,asc,arg,ecc=i+di,asc+dO,arg+dw,ecc+de
    axis=a*(1-decay)**2
    return torch.stack([inc,asc,ecc,arg,m+shift+phase,K/axis**1.5,axis,b],1)


def decode(state):
    """Eccentric longitude solve and periodic mapping. TEME km and km/s."""
    i,O,e0,w,M,n,a,b=state.T
    e=e0.clamp(1.e-6,.999999)
    c,s=i.cos(),i.sin()
    z=c*c
    inv=1/(a*(1-e*e))
    x=e*w.cos()
    y=e*w.sin()-.5*L*s*inv
    longitude=M+w-.25*L*s*(3+5*c)*inv*x/(1+c).clamp(min=1.5e-12)
    E=longitude
    for _ in range(10):
        E=E+((longitude-E+x*E.sin()-y*E.cos())/(1-x*E.cos()-y*E.sin())).clamp(-.95,.95)
    ec=x*E.cos()+y*E.sin()
    es=x*E.sin()-y*E.cos()
    B=1-x*x-y*y
    p=(a*B).clamp(min=1e-8)
    r=(a*(1-ec)).clamp(min=1e-8)
    q=es/(1+B.clamp(min=0).sqrt())
    su=(E.sin()-y-x*q)*a/r
    cu=(E.cos()-x+y*q)*a/r
    sin2,cos2=2*su*cu,1-2*su*su
    k=.5*J/p
    j=k/p
    radius=r*(1-1.5*j*B.clamp(min=0).sqrt()*(3*z-1))+.5*k*(1-z)*cos2
    u=torch.atan2(su,cu)-.25*j*(7*z-1)*sin2
    O=O+1.5*j*c*sin2
    i=i+1.5*j*c*s*cos2
    vr=a.sqrt()*es/r-n*k*(1-z)*sin2/K
    vt=p.sqrt()/r+n*k*((1-z)*cos2+1.5*(3*z-1))/K
    X=torch.stack([O.cos(),O.sin(),0*i],1)
    Y=torch.stack([-i.cos()*O.sin(),i.cos()*O.cos(),i.sin()],1)
    radial=X*u.cos()[:,None]+Y*u.sin()[:,None]
    tangent=Y*u.cos()[:,None]-X*u.sin()[:,None]
    pos=R*radius[:,None]*radial
    vel=R*K/60*(vr[:,None]*radial+vt[:,None]*tangent)
    ok=(e0>=-.001)&(e0<1)&(B>0)&(radius>=1)&torch.isfinite(pos).all(1)
    return pos,vel,ok

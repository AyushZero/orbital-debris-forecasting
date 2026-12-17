"""Optional CPU-compiled RK4 evaluation with the same force equations as Hybrid."""
from math import cos, sin, sqrt, exp, tanh
import numpy as np
from numba import njit
import torch

from .model import elements, cartesian, MU, R, J2, AU

FORCE_ORDER = ("j2","sun","moon","srp","drag")


@njit(cache=True)
def length(x):
    return sqrt(x@x)


@njit(cache=True)
def xyz(y):
    p,f,g,h,k,long = y
    d = 1+h*h+k*k
    a = np.array((1+h*h-k*k,2*h*k,-2*k))/d
    b = np.array((2*h*k,1-h*h+k*k,2*h))/d
    c,s = cos(long),sin(long)
    return (p/(1+f*c+g*s)*(c*a+s*b),
            sqrt(MU/p)*(-(s+g)*a+(c+f)*b))


@njit(cache=True)
def rhs(t,y,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1):
    p,f,g,h,k,long = y
    c,s = cos(long),sin(long)
    w = 1+f*c+g*s
    scale = sqrt(p/MU)
    rate = w*w/(p*scale)
    r,v = xyz(y)
    d = length(r)
    radial = r/d
    H = np.cross(r,v)
    normal = H/length(H)
    acc = np.zeros(3)
    if forces[0]:
        z = radial[2]
        acc = (1.5*J2*MU*R**2/d**4*(5*z*z-1))*radial
        acc[2] -= 3*J2*MU*R**2/d**4*z
    if forces[1] or forces[2] or forces[3]:
        hour = int(t//3600)
        body = bodies[hour]+(t/3600-hour)*(bodies[hour+1]-bodies[hour])
        sun, moon = body[:3],body[3:]
        if forces[1]:
            rel = sun-r
            acc += 1.32712440018e20*(rel/length(rel)**3-sun/length(sun)**3)
        if forces[2]:
            rel = moon-r
            acc += 4.90487e12*(rel/length(rel)**3-moon/length(moon)**3)
        if forces[3]:
            axis = sun/length(sun)
            if r@axis >= 0 or length(np.cross(r,axis)) > R:
                rel = r-sun
                acc += 4.56e-6*1.3*area*AU**2*rel/length(rel)**3
    if forces[4]:
        altitude = (d-R)/1000
        day = min(int((t+start)//86400),len(profiles)-1)
        height = min(max((altitude-100)/50,0.),len(profiles[day])-1.)
        lo = min(int(height),len(profiles[day])-2)
        row = profiles[day]
        log_rho = row[lo]+(height-lo)*(row[lo+1]-row[lo])
        if learn_density:
            slot = min(int((t+start)//10800)+1,len(kp)-1)
            features = np.array(((altitude-600)/400,(flux[day]-120)/80,kp[slot]/9,kp[slot-1]/9))
            log_rho += 2*tanh((w1@np.tanh(w0@features+b0))[0]+b1[0])
        relative = v-7.292115e-5*np.array((-r[1],r[0],0.))
        acc -= .5*2.2*area*exp(log_rho)*length(relative)*relative
    A = acc@radial
    B = acc@np.cross(normal,radial)
    C = acc@normal
    q = (h*s-k*c)*C/w
    tilt = (1+h*h+k*k)*C/(2*w)
    return np.array((scale*2*p*B/w,
                     scale*(A*s+((w+1)*c+f)*B/w-g*q),
                     scale*(-A*c+((w+1)*s+g)*B/w+f*q),
                     scale*tilt*c,scale*tilt*s,rate+scale*q))


@njit(cache=True)
def segment(t,end,step,y,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1):
    for _ in range(int(np.ceil((end-t)/step))+1):
        if t >= end:
            return y
        dt = min(step,end-t)
        a = rhs(t,y,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1)
        b = rhs(t+dt/2,y+dt*a/2,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1)
        c = rhs(t+dt/2,y+dt*b/2,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1)
        d = rhs(t+dt,y+dt*c,bodies,profiles,flux,kp,start,area,forces,learn_density,w0,b0,w1,b1)
        y = y+dt/6*(a+2*b+2*c+d)
        t += dt
        radius = y[0]/(1+y[1]*cos(y[5])+y[2]*sin(y[5]))
        if not R+120000 < radius <= R+2100000:
            raise ArithmeticError("outside altitude domain or divergent state")
    raise ArithmeticError("integration did not reach target")


def propagate(net,x,env,area,targets,step,start=0.):
    if step<=0:
        raise ValueError("invalid integration step")
    y = elements(x).numpy()
    tensors = tuple(a.numpy() for a in env[:4])
    force_flags = np.array([name in net.forces for name in FORCE_ORDER])
    learned = net.variant in ("density","joint")
    layers = net.density[0],net.density[2]
    weights = tuple(p.detach().numpy() for layer in layers for p in (layer.weight,layer.bias))
    t = start
    for end in targets:
        if end < t:
            raise ValueError("unordered epochs")
        y = segment(t,end,step,y,*tensors,env[4],float(area),force_flags,learned,*weights)
        t = end
        yield cartesian(torch.from_numpy(y))

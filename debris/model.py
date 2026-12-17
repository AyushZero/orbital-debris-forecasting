"""Single-trajectory, double precision modified equinoctial neural ODE."""
import torch
from torch import nn, stack, sin, cos
from torch.linalg import vector_norm as norm, cross
from .environment import sample

MU, R, J2 = 3.986004418e14, 6378137., 1.08262668e-3
AU = 149597870700.
FORCES = frozenset(("j2","sun","moon","srp","drag"))


def basis(h,k):
    d = 1+h*h+k*k
    return (stack((1+h*h-k*k,2*h*k,-2*k))/d,
            stack((2*h*k,1-h*h+k*k,2*h))/d)


def elements(x):
    r,v = x[:3],x[3:]
    H = cross(r,v)
    n = H/norm(H)
    if (1+n[2]) < 1e-8:
        raise ValueError("retrograde singularity")
    h,k = -n[1]/(1+n[2]), n[0]/(1+n[2])
    a,b = basis(h,k)
    e = cross(v,H)/MU-r/norm(r)
    return stack((H@H/MU,e@a,e@b,h,k,torch.atan2(r@b,r@a)))


def cartesian(y):
    p,f,g,h,k,L = y
    a,b = basis(h,k)
    c,s = cos(L),sin(L)
    r = p/(1+f*c+g*s)*(c*a+s*b)
    v = torch.sqrt(MU/p)*(-(s+g)*a+(c+f)*b)
    return torch.cat((r,v))


def mlp(n):
    net = nn.Sequential(nn.Linear(n,16),nn.Tanh(),nn.Linear(16,1)).double()
    nn.init.zeros_(net[-1].weight)
    nn.init.zeros_(net[-1].bias)
    return net


class Hybrid(nn.Module):
    def __init__(self, variant, forces=FORCES, reference=.02):
        super().__init__()
        if variant not in ("fixed","density","encoder","joint") or set(forces)-FORCES or reference <= 0:
            raise ValueError("unknown model, force or invalid area reference")
        self.variant, self.forces, self.reference = variant, forces, reference
        self.density = mlp(4)
        self.phi = nn.Sequential(nn.Linear(4,16),nn.Tanh()).double()
        self.readout = mlp(16)

    def area(self, prefix):
        offset = prefix.new_zeros(())
        if self.variant in ("encoder","joint"):
            offset = 3*torch.tanh(self.readout(self.phi(prefix).mean(0)).squeeze())
        return self.reference*offset.exp(), offset

    def correction(self, features):
        if self.variant in ("density","joint"):
            return 2*torch.tanh(self.density(features).squeeze())
        return features.new_zeros(())

    def rhs(self, t, y, env, area):
        p,f,g,h,k,L = y
        c,s = cos(L),sin(L)
        w = 1+f*c+g*s
        scale = torch.sqrt(p/MU)
        rate = w*w/(p*scale)
        if not self.forces:
            return torch.cat((torch.zeros_like(y[:5]),rate.view(1)))
        x = cartesian(y)
        r,v = x[:3],x[3:]
        d = norm(r)
        radial = r/d
        H = cross(r,v)
        normal = H/norm(H)
        z = r.new_tensor([0.,0.,1.])
        acc = torch.zeros_like(r)
        if "j2" in self.forces:
            u = radial[2]
            acc = 1.5*J2*MU*R**2/d**4*((5*u*u-1)*radial-2*u*z)
        if self.forces-{"j2"}:
            sun,moon,rho,feat = sample(env,t,(d-R)/1000)
            for name,b,mu in (("sun",sun,1.32712440018e20),("moon",moon,4.90487e12)):
                if name in self.forces:
                    acc = acc+mu*((b-r)/norm(b-r)**3-b/norm(b)**3)
            if "srp" in self.forces:
                axis = sun/norm(sun)
                lit = ((r@axis >= 0) | (norm(cross(r,axis)) > R)).double()
                acc = acc+lit*4.56e-6*1.3*area*AU**2*(r-sun)/norm(r-sun)**3
            if "drag" in self.forces:
                rel = v-7.292115e-5*cross(z,r)
                acc = acc-.5*2.2*area*rho*self.correction(feat).exp()*norm(rel)*rel
        A,B,C = acc@radial,acc@cross(normal,radial),acc@normal
        q = (h*s-k*c)*C/w
        tilting = (1+h*h+k*k)*C/(2*w)
        return stack((scale*2*p*B/w,
                      scale*(A*s+((w+1)*c+f)*B/w-g*q),
                      scale*(-A*c+((w+1)*s+g)*B/w+f*q),
                      scale*tilting*c,scale*tilting*s,rate+scale*q))

    def propagate(self, x, env, area, targets, step=60., start=0.):
        if step <= 0:
            raise ValueError("invalid integration step")
        y = elements(x)
        t = start
        for end in targets:
            if end < t:
                raise ValueError("unordered epochs")
            while t < end:
                dt = min(step,end-t)
                a = self.rhs(t,y,env,area)
                b = self.rhs(t+dt/2,y+dt*a/2,env,area)
                c = self.rhs(t+dt/2,y+dt*b/2,env,area)
                d = self.rhs(t+dt,y+dt*c,env,area)
                y = y+dt/6*(a+2*b+2*c+d)
                t += dt
                radius = y[0]/(1+y[1]*cos(y[5])+y[2]*sin(y[5]))
                if not R+120000 < radius <= R+2100000:
                    raise ArithmeticError("outside altitude domain or divergent state")
            yield cartesian(y)

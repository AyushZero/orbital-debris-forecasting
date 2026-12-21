"""First-order, near-circular short-period mapping of predicted mean positions."""
import torch
from research.raw_orbit import J2,R


def instantaneous(p,state):
    i,O,e,arg,M,n,c,a,d=state.T
    j=1.5*J2*(R/a)**2/(1-e*e)**2
    O=O-n*d*j*i.cos()
    normal=torch.stack([O.sin()*i.sin(),-O.cos()*i.sin(),i.cos()],1)
    r=p.norm(dim=1)
    radial=p/r[:,None]
    along=torch.linalg.cross(normal,radial)
    node=torch.stack([O.cos(),O.sin(),O*0],1)
    x=(radial*node).sum(1)
    y=-(along*node).sum(1)
    # First-order forced eccentricity along the orbit's in-plane north axis.
    J3=-2.53215306e-6
    forced=-J3*R*i.sin()/(2*J2)
    # J2 radial and twice-per-revolution oscillations in a rotating orbital basis.
    q=J2*R**2/a
    dr=-forced*y+q*(-.75*(3*i.cos()**2-1)+.25*i.sin()**2*(x*x-y*y))
    ds=-2*forced*x+q*(.125*(1-7*i.cos()**2)+.75*i.cos()**2)*2*x*y
    dw=-q*.75*i.sin()*i.cos()*y
    return p+dr[:,None]*radial+ds[:,None]*along+dw[:,None]*normal

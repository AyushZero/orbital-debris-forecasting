"""Research-only review helpers. No collision probabilities."""
import numpy as np
from scipy.optimize import minimize_scalar


def review(primary,secondary,radius):
    """Nominal primary alerts followed by secondary-only reviews. Keep both TCAs."""
    if not np.isfinite(radius) or radius<=0:
        raise ValueError('Invalid review radius')
    pairs={}
    for label,rows in [('primary',primary),('secondary',secondary)]:
        for a in rows:
            if not np.isfinite([a['km'],a['t']]).all() or a['km']<0 or a['i']==a['j']:
                raise ValueError('Invalid encounter')
            if a['km']>radius:
                continue
            key=tuple(sorted((a['i'],a['j'])))
            record=pairs.setdefault(key,{})
            if label not in record or record[label]['km']>a['km']:
                record[label]=a
    return sorted(pairs.values(),key=lambda r:('primary' not in r,
                         r.get('primary',r.get('secondary'))['km']))


def direct_pass(relative_position,estimate,start,end,span):
    """Local position-only verification near a screened TCA, time in seconds.

    The caller supplies signed relative position evaluated by the propagator.
    This cannot find missed pairs. A bracket edge requires a wider search.
    """
    if not np.isfinite([estimate,start,end,span]).all() or not start<=estimate<=end or start>=end or span<=0:
        raise ValueError('Invalid TCA bracket')
    lo=max(start,estimate-span)
    hi=min(end,estimate+span)
    def distance2(t):
        v=np.asarray(relative_position(t),float)
        if v.shape!=(3,) or not np.isfinite(v).all():
            raise ValueError('Invalid relative position')
        return v@v
    fit=minimize_scalar(lambda dt:distance2(estimate+dt),method='bounded',
                        bounds=(lo-estimate,hi-estimate),options={'xatol':1e-5})
    if not fit.success:
        raise ArithmeticError('TCA refinement failed')
    t=min([lo,estimate,estimate+fit.x,hi],key=distance2)
    return dict(t=float(t),km=float(np.sqrt(distance2(t))),edge=bool(t==lo or t==hi))

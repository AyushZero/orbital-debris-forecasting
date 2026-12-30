"""Standalone cloud exposure for a common forecast epoch, no outcome data required."""
import argparse
from pathlib import Path
import numpy as np
from research.cloud_exposure import probes,RADII,period,mixed_exposure,counts


def forecast(ids,states,*,targets=None,radii=RADII,valid=None,survival=None,n=512):
    """Orbit means conditional on uniform fragment phase and fixed osculating orbits.

    Supply a full issued list with a validity mask, in TEME km and km/s at ONE
    forecast epoch. Survival is optional [object] or [object, scenario], columns
    representing aligned equiprobable common conditions. Trajectory geometry is
    held fixed. Excluded objects are reported separately, never inferred dead.
    """
    ids=np.asarray(ids,dtype=str)
    states=np.asarray(states,float)
    if (ids.ndim!=1 or len(ids)==0 or len(set(ids))!=len(ids) or
        np.any(ids=='') or states.shape!=(len(ids),6)):
        raise ValueError('Require one unique ID per center state')
    keep=np.ones(len(ids),dtype=bool) if valid is None else np.asarray(valid)
    if keep.shape!=ids.shape or keep.dtype.kind!='b' or not keep.any():
        raise ValueError('Supply a boolean mask with at least one valid orbit')
    grid=probes() if targets is None else np.asarray(targets,float)
    radii=np.asarray(radii,float)
    values=mixed_exposure(states[keep],grid,radii,n)
    mean=counts(values)
    result=dict(targets=grid,radii_km=radii,included=ids[keep],excluded=ids[~keep],
                geometric_count=mean,geometric_fragment_seconds=mean*period(grid[:,0,None]))
    if survival is not None:
        s=np.asarray(survival,float)
        if s.ndim==1:
            s=s[:,None]
        if (s.ndim!=2 or s.shape[0]!=len(ids) or s.shape[1]<1 or not np.isfinite(s).all()
            or s.min()<0 or s.max()>1):
            raise ValueError('Invalid probabilities or ID alignment')
        weighted=np.einsum('por,om->prm',values,s[keep])
        result.update(scenario_count=weighted,weighted_count=weighted.mean(2),
                      weighted_fragment_seconds=weighted.mean(2)*period(grid[:,0,None]),
                      excluded_survival_mass=s[~keep].sum(0))
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='NPZ with ids, states and optional valid, targets, radii, survival')
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    with np.load(args.input,allow_pickle=False) as data:
        result=forecast(**{k:data[k] for k in data.files})
    with args.output.open('xb') as stream:
        np.savez_compressed(stream,**result)

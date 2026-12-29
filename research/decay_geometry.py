"""Exact squared position residual split in the reference instantaneous orbital plane.

Wrapped in-plane separation is geometric. Neither orbit count nor a causal
drag attribution follows from this identity. Reference is a catalog GP proxy.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from research.decay_audit import BASE,ARCHIVE,H


def split(ref,p):
    norm=lambda x:np.linalg.norm(x,axis=1)
    dot=lambda x,y:np.sum(x*y,axis=1)
    r=ref[:,:3]
    radial=r/norm(r)[:,None]
    h=np.cross(r,ref[:,3:6])
    normal=h/norm(h)[:,None]
    x=dot(p,radial)
    y=dot(p,np.cross(normal,radial))
    cross=dot(p,normal)
    radius=np.hypot(x,y)
    dr=radius-norm(r)
    angle=np.arctan2(y,x)
    chord=2*np.sqrt(radius*norm(r))*np.sin(angle/2)
    error=norm(p-r)
    np.testing.assert_allclose(chord**2+cross**2+dr**2,error**2,atol=1e-7,rtol=1e-10)
    return error,chord,dr,cross,np.degrees(angle)


def run(audit,out):
    out.mkdir(parents=True,exist_ok=False)
    d=pd.read_csv(audit/'objects.csv',dtype={'id':str})
    tables=[]
    for (panel,h),g in d[d.matched].groupby(['panel','h']):
        name=f'{panel}_{h}d.npz'
        with np.load(BASE/name) as b,np.load(ARCHIVE/name) as a:
            assert np.array_equal(b['ids'],g.id)
            both=(b['sgp4'][:,6]==1)&(a['shared'][:,6]==1)
            for m,source in [('shared',a),('sgp4',b)]:
                err,chord,dr,cross,angle=split(b['reference'][both],source[m][both,:3])
                np.testing.assert_allclose(g[m+'_km'][both],err,atol=.001,rtol=0)
                q=g[both].assign(error=err,chord=chord,dr=dr,cross=cross,angle=angle)
                for label,part in [('cosmos1408',q[q.cloud=='cosmos1408']),('above700',q[q.hp>=700])]:
                    if part.empty:continue
                    tables.append(dict(panel=panel,h=h,group=label,model=m,n=len(part),
                        median_km=part.error.median(),abs_angle_deg=part.angle.abs().median(),
                        circular_resultant=abs(np.exp(1j*np.deg2rad(part.angle)).mean()),
                        phase_share=(part.chord**2).sum()/(part.error**2).sum(),
                        projected_radius_km=part.dr.abs().median(),normal_km=part.cross.abs().median(),
                        geometric_floor_km=np.median(np.hypot(part.dr,part.cross))))
    df=pd.DataFrame(tables)
    df.to_csv(out/'geometry.csv',index=False,mode='x')
    print(df.query("group=='cosmos1408'").round(4).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--audit',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    run(**vars(cli.parse_args()))

"""Matched GP comparison and separate full-prefix sensitivity tables."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from research.exposure_replay import H,FAMILIES,MODELS
from research.cloud_exposure import counts,RADII
from research.cloud_phase_audit import latitude_arg

KINDS=('fixed','mixed','random_target')
ROOT=Path('results')
MAIN=ROOT/'exposure-replay-v1'
FINE=ROOT/'exposure-fine-v1'
SURV=ROOT/'common-survival-v1'


def read(folder,m):
    with np.load(folder/(m+'.npz')) as f:
        ids=pd.Index(f['ids'][f['ok']])
        assert ids.is_unique
        return dict(ids=ids,state=f['state'][f['ok']],**{k:f[k] for k in KINDS})


def take(a,keys):
    ix=a['ids'].get_indexer(keys)
    if (ix<0).any():
        raise ValueError('Unmatched ID')
    return ix


def summary(x,y):
    err=x-y
    return dict(mean=y.mean(),estimate=x.mean(),n_positive=int((y>0).sum()),pred_positive=int((x>0).sum()),
                mae=abs(err).mean(),rmse=np.sqrt(np.mean(err**2)),bias=err.mean(),
                rank=np.corrcoef(rankdata(x),rankdata(y))[0,1] if np.ptp(x)>0 and np.ptp(y)>0 else np.nan,
                ratio=abs(err).mean()/y.mean() if y.mean()>0 else np.nan)


def phase(state):
    return latitude_arg(state[:,:3],state[:,3:])


def run(out):
    out.mkdir(exist_ok=False)
    with np.load(MAIN/'protocol.npz') as settings:
        grid=settings['targets']
    df=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    with np.load(SURV/'conditional.npz') as z:
        conditional=1-z['prob']
    np.testing.assert_allclose(conditional.mean(1),df.joint_survival,atol=1e-10)
    metrics=[]
    cohorts=[]
    alignment=[]
    raw=[]
    sensitivity=[]
    for h in H:
        for family in FAMILIES:
            folder=MAIN/f'{family}_{h}'
            data={m:read(folder,m) for m in (*MODELS,'target','later')}
            table=df[(df.panel=='sync')&(df.h==h)&(df.family==family)].copy()
            table['idx']=table.index
            table=table.set_index('id',verify_integrity=True)
            if not all(d['ids'].isin(table.index).all() for d in data.values()):
                raise ValueError('Unknown IDs')
            for parent in ([family,'iridium','cosmos2251'] if family=='both2009' else [family]):
                part=table if parent==family else table[table.cloud==parent]
                base=dict(h=h,family=family,parent=parent)
                ref=part.index.intersection(data['target']['ids'])
                common=ref
                for m in MODELS:
                    common=common.intersection(data[m]['ids'])
                alt=common.intersection(data['later']['ids'])
                cohorts.append(dict(**base,issued=len(part),confirmed=len(ref),common=len(common),later=len(alt),
                    unknown=sum(part.status<0),earlier=sum(part.status==1),later_tracking=sum(part.status==0),
                    **{m+'_invalid':int((~part.index.isin(data[m]['ids'])).sum()) for m in MODELS}))
                for m in MODELS:
                    a=data[m]
                    if parent==family:
                        valid=part.index.intersection(a['ids'])
                        ix=take(a,valid)
                        weights=part.loc[valid]
                        for kind in KINDS:
                            f=a[kind][:,ix]
                            plain=counts(f)
                            centered=counts(f,1-weights.centered)
                            joint=counts(f,weights.joint_survival)
                            members=np.einsum('por,om->prm',f,conditional[weights.idx])
                            np.testing.assert_allclose(joint,members.mean(2),atol=1e-10)
                            for j,r in enumerate(RADII):
                                sensitivity.append(pd.DataFrame(dict(**base,model=m,kind=kind,radius=r,
                                   probe=np.arange(len(grid)),valid=len(valid),issued=len(part),plain=plain[:,j],
                                   centered=centered[:,j],joint=joint[:,j],min_path=members[:,j].min(1),
                                   max_path=members[:,j].max(1))))
                for panel,keys,label in [('primary',common,'target'),('repeat',alt,'target'),('later',alt,'later')]:
                    reference=data[label]
                    j=take(reference,keys)
                    y=counts(reference['fixed'][:,j])
                    theta=phase(reference['state'][j])
                    table_raw={'probe':np.repeat(np.arange(len(grid)),len(RADII)),
                               'radius':np.tile(RADII,len(grid)),'truth':y.ravel()}
                    for m in MODELS:
                        a=data[m]
                        ix=take(a,keys)
                        diff=phase(a['state'][ix])-theta
                        alignment.append(dict(**base,panel=panel,model=m,n=len(keys),
                            mean_cos=np.cos(diff).mean(),resultant=abs(np.exp(1j*diff).mean()),
                            ref_resultant=abs(np.exp(1j*theta).mean()),median_deg=np.median(abs(np.angle(np.exp(1j*diff))))*180/np.pi))
                        for kind in KINDS:
                            x=counts(a[kind][:,ix])
                            table_raw[m+'_'+kind]=x.ravel()
                            for k,r in enumerate(RADII):
                                metrics.append(dict(**base,panel=panel,model=m,kind=kind,radius=r,n=len(keys),
                                                    **summary(x[:,k],y[:,k])))
                    raw.append(pd.DataFrame(table_raw).assign(**base,panel=panel))
    for name,rows in [('scores',metrics),('coverage',cohorts),('alignment',alignment),
                      ('forecasts',pd.concat(sensitivity)),('matched',pd.concat(raw))]:
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
    pd.DataFrame(grid,columns=['altitude','inclination','node','phase']).to_csv(out/'probes.csv',index_label='probe')
    d=pd.DataFrame(metrics)
    d=d[(d.parent==d.family)&(d.panel=='primary')]
    print(d[d.radius==150].pivot_table(index=['family','h'],columns=['model','kind'],values='mae').round(5).to_string())
    print(d.groupby(['radius','model','kind'])[['mae','rank','ratio','n_positive']].mean().round(4))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',required=True,type=Path)
    run(cli.parse_args().out)

"""D1. Full issuance cohorts. Only development panels, no validation reads."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sgp4.api import Satrec,WGS72
from research.attribution import BASE,ARCHIVE,OUT,regression,inputs,Memory,evolve,event
from research.cloud_memory import moments
from research.native_elements import R,coefficients
from research.r3_train import cache,FOLDS,ROOT,H
from research.r6_models import prefix
from research.cloud_count_bounds import bounds

PARENTS={'cosmos1408','cosmos2251','fengyun','iridium'}
MODES=('legacy','exposure','decay','peer')


def cohorts(c):
    rows=[]
    for label in ('original','sync'):
        group=json.loads((BASE/(label+'.json')).read_text())
        assert {r['cloud'] for r in group}==PARENTS
        idx=c.sync==(label=='sync')
        assert list(c.ids[idx])==[r['id'] for r in group]
        rows.extend(group)
    assert all(event(r['cloud'])==f for r,f in zip(rows,c.family,strict=True))
    return rows


def metadata(rows,c):
    issue=np.array([r['issue']/86400 for r in rows])
    origin=np.array([r['times'][-1]/86400 for r in rows])
    np.testing.assert_allclose(issue-origin,c.delta,atol=1e-9,rtol=0)
    assert np.all((c.delta>=0)&(c.delta<=1))
    hp=(R*(c.s[:,6]*(1-c.s[:,2])-1)).numpy()
    df=pd.DataFrame(dict(id=c.ids,cloud=[r['cloud'] for r in rows],
        panel=np.where(c.sync,'sync','original'),origin=origin,issue=issue,hp=hp,
        band=np.digitize(hp,[400,450,600])))
    df['common']=df.duplicated(['cloud','id'],keep=False)
    assert not df.duplicated(['panel','id']).any()
    df['mixed_launch']=[len({p[0][9:14] for p in r['history']})>1 for r in rows]
    df['bad_fit']=[any(float(p[1][52:63])<=6.5 for p in r['history']) for r in rows]
    return df


def labels(df,c,rows,h):
    y=c.status[:,H.index(h)].copy()
    later=np.array([any(v[0]>r['issue']+(h+1)*86400 for v in r['targets'].values()) for r in rows])
    conflict=(y==1)&later
    y[(y<0)&later]=0
    y[conflict]=-1
    return df.assign(h=h,status=y,conflict=conflict,matched=[str(h) in r['targets'] for r in rows])


def archived(c,mode,h):
    exits=np.full(len(c.ids),-1)
    for fold in FOLDS:
        with np.load(ROOT/f'{fold}_{mode}_{h}.npz') as saved:
            ix=saved['ix']
            assert np.array_equal(ix,np.flatnonzero(c.family==fold))
            exits[ix]=~saved['live'].astype(bool)
    assert (exits>=0).all()
    return exits.astype(bool)


def counts(df,method):
    x=df[method].to_numpy(bool)
    y=df.status.to_numpy()
    n=len(x)
    a=int((y==1).sum())
    b=int((y==0).sum())
    hit=int((x&(y==1)).sum())
    false=int((x&(y==0)).sum())
    return dict(n=n,earlier=a,later=b,censored=n-a-b,crossed=int(x.sum()),hits=hit,
                false_exit=false,missed=a-hit,matched=int(df.matched.sum()),
                conflict=int(df.conflict.sum()),unmatched_exits=int((x&~df.matched).sum()),
                **bounds(n,a,b,n-a-b,int(x.sum()),hit,false))


def verify(df):
    old=pd.read_csv('results/r4-v1/survival.csv')
    for r in old.itertuples():
        part=df[(df.panel==r.panel)&(df.cloud==r.cloud)&(df.h==r.h)]
        if r.band>=0:part=part[part.band==r.band]
        metrics=counts(part,r.model)
        for field in old.columns[5:]:
            assert metrics[field]==getattr(r,field),(r,field,metrics)
    assert len(old)==432


def parameters(rows,c):
    s,x,anchors=inputs(rows)
    torch.testing.assert_close(s,c.s)
    params={}
    for name,root in [('shared',ARCHIVE),('regression',OUT)]:
        z=torch.full_like(anchors,float('nan'))
        for fold in FOLDS:
            k=np.flatnonzero(c.family==fold)
            weights=json.loads((root/(fold+'.json')).read_text())
            assert set(weights['ids']).isdisjoint(c.ids[k])
            norm=((x[k]-x.new_tensor(weights['mu']))/x.new_tensor(weights['sd'])).clamp(-4,4)
            predictions=[]
            for state in (weights['weights'] if name=='regression' else weights['nets']['shared']):
                model=regression() if name=='regression' else Memory('shared')
                model.load_state_dict({u:x.new_tensor(v) for u,v in state.items()})
                predictions.append(model(norm,anchors[k]))
            z[k]=torch.stack(predictions).mean(0)
        assert torch.isfinite(z).all()
        params[name]=z
    return params


def gp(rows,c):
    # SGP4 mean elements are updated by sgp4_tsince. Preserve non-decay errors
    # as unresolved if a proxy crossing was not previously seen.
    fits=[]
    crossing=np.full(len(rows),np.inf)
    errors=np.zeros((len(rows),len(H)),int)
    for i,r in enumerate(rows):
        sats=[Satrec.twoline2rv(*p,WGS72) for p in r['history']]
        if any(float(p[1][52:63])<=6.5 for p in r['history']):
            # No validated fit for a mixed deep/near Earth history. Mask below.
            fits.append(c.s.new_tensor([[0.,0.,1.]]))
        else:
            fits.append(prefix(sats,[round(t*1e6) for t in r['times']])[5])
        sat=sats[-1]
        for day in range(181):
            code,*_=sat.sgp4_tsince((day+c.delta[i])*1440)
            if code or sat.am*(1-sat.em)<=1+100/R:
                errors[i,np.asarray(H)>=day]=code
                if code in (0,6):crossing[i]=day
                break
    return torch.cat(fits),crossing,errors


def memory_exit(s,z,d):
    # Angular rates do not enter the archived mean-perigee cutoff.
    unit=s.clone()
    unit[:,7]=1.
    C,A=coefficients(unit)[7:9]
    loss,_=moments(z,d)
    a=s[:,6]/(1+3*loss)**(2/3)
    e=(s[:,2]-A/C*loss).clamp_min(0)
    return (a*(1-e)<=1+100/R).numpy()


def positions(rows,meta,c,params,h):
    out=np.full(len(rows),np.nan)
    scores={}
    for panel in ('original','sync'):
        k=np.flatnonzero((meta.panel==panel)&meta.matched)
        with np.load(BASE/f'{panel}_{h}d.npz') as a:
            assert np.array_equal(a['ids'],c.ids[k])
            d=c.s.new_tensor(a['times']/86400-meta.origin.to_numpy()[k])
            for name,z in params.items():
                p,_,ok=evolve(c.s[k],d,z[k])
                scores.setdefault(name,out.copy())[k]=np.where(ok,np.linalg.norm(p.numpy()-a['reference'][:,:3],axis=1),20000.)
    return scores


@torch.no_grad()
def run(out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    df=metadata(rows,c)
    params=parameters(rows,c)
    params['fitted'],gp_exit,gp_error=gp(rows,c)
    tables=[]
    for j,h in enumerate(H):
        g=labels(df,c,rows,h)
        for name in MODES:g[name]=archived(c,name,h)
        g['sgp4']=gp_exit<=h
        g['gp_error']=gp_error[:,j]
        for name,z in params.items():
            g[name]=memory_exit(c.s,z,c.s.new_tensor(c.delta+h))
        for name,err in positions(rows,g,c,params,h).items():g[name+'_km']=err
        tables.append(g)
    full=pd.concat(tables,ignore_index=True)
    full['fitted']=full.fitted.astype('boolean')
    full.loc[full.bad_fit,'fitted']=pd.NA
    full.loc[full.bad_fit,'fitted_km']=np.nan
    verify(full)
    old=pd.read_csv(OUT/'paired.csv',dtype={'id':str})
    keys=['id','cloud','panel','h']
    paired=full[full.matched].merge(old[keys+['shared','regression','sgp4']].rename(
        columns={k:k+'_old' for k in ('shared','regression','sgp4')}),on=keys,validate='1:1')
    assert len(paired)==len(old)==16102
    for name in ('shared','regression'):
        np.testing.assert_allclose(paired[name+'_km'],paired[name+'_old'],atol=.001,rtol=0)
    full=full.merge(paired[keys+['sgp4_old']].rename(columns={'sgp4_old':'sgp4_km'}),on=keys,how='left',validate='1:1')
    full.to_csv(out/'objects.csv',index=False,mode='x')
    result=[]
    for (panel,cloud,h),g in full.groupby(['panel','cloud','h']):
        for subset,q in [('all',g),('common',g[g.common]),('unique',g[~g.common])]:
            if q.empty:continue
            for method in [*MODES,*params,'sgp4']:
                unresolved=~q.gp_error.isin([0,6]) if method=='sgp4' else np.zeros(len(q),bool)
                if method=='fitted':unresolved=q.bad_fit
                result.append(dict(panel=panel,cloud=cloud,h=h,subset=subset,model=method,
                    unresolved=int(unresolved.sum()),**counts(q[~unresolved],method)))
    result=pd.DataFrame(result)
    result.to_csv(out/'counts.csv',mode='x',index=False)
    print('R4 replay 432 cells. Position replay',len(paired),'matched rows.')
    print(result.query("cloud=='cosmos1408' and h==180 and subset=='all'")[
        ['panel','model','n','earlier','crossed','missed','false_exit','unresolved']].to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)

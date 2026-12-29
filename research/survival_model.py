"""Development-only proxy survival. No edits to the orbital trajectory or position score."""
import argparse,json
import numpy as np
import pandas as pd
from scipy.optimize import minimize,minimize_scalar
from scipy.special import ndtr
from research.survival_grid import ROOT,Path,FOLDS,H,GRID,UNIT,read,thresholds


def exit_probability(cut,mu,sigma,stride=1):
    """Log2 multiplier rounded to nearest grid point, with tail mass at endpoints."""
    k=np.asarray(cut)
    if (not np.issubdtype(k.dtype,np.integer) or (k<0).any() or (k>len(GRID)).any()
        or stride not in (1,2) or not np.isfinite([mu,sigma]).all() or sigma<0):
        raise ValueError('Invalid probability arguments')
    values=GRID[::stride]
    first=(k+stride-1)//stride
    edges=np.r_[-np.inf,(values[:-1]+values[1:])/2,np.inf]
    if sigma==0:return (mu>=edges[first]).astype(float)
    return ndtr((mu-edges[first])/sigma)


def calibrate(frame):
    """Fit a common distribution across horizons by event-balanced Brier score."""
    df=frame[frame.status>=0]
    weight=1/df.groupby(['family','h']).row.transform('size').to_numpy()
    weight/=weight.sum()
    a=np.bincount(df.cut,weights=weight,minlength=len(GRID)+1)
    b=np.bincount(df.cut,weights=weight*df.status,minlength=len(GRID)+1)
    def objective(pair):
        p=exit_probability(np.arange(len(a)),*pair)
        return float((a*p*p-2*b*p+b).sum())
    centered=minimize_scalar(lambda s:objective([0.,s]),bounds=(.125,1.5),method='bounded',
                             options={'xatol':1e-9})
    trials=[minimize(objective,[m,s],method='L-BFGS-B',bounds=[(-1.,1.),(.125,1.5)],
                     options={'ftol':1e-13,'gtol':1e-10}) for m in (-.5,0.,.5) for s in (.25,1.)]
    best=min((v for v in trials if v.success),key=lambda v:v.fun)
    if not centered.success:raise ArithmeticError('Spread fit failed')
    # Break equal-score ties toward the identity multiplier.
    point=min(sorted(GRID[abs(GRID)<=1],key=abs),key=lambda x:objective([x,0.]))
    return {'survival':best.x.tolist(),'centered':[0.,float(centered.x)],'bias_only':[float(point),0.]}


def stack(table,labels):
    keys=['panel','id','row','cloud']
    long=table.melt(id_vars=keys+['family'],value_vars=list(map(str,H)),var_name='h',value_name='cut')
    long['h']=long.h.astype(int)
    df=long.merge(labels,on=keys+['h'],validate='1:1')
    assert len(df)==len(long)
    return df


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    labels=read(ROOT/'geometry-v3/exits.csv')[['panel','id','row','cloud','h','status','geometry','dynamic','control','shared']]
    outer=stack(read(source/'outer.csv'),labels)
    assert len(outer)==len(labels)==25365
    assert np.array_equal(outer.cut<=UNIT,outer.geometry)
    fits=[]
    inner=[]
    for held in FOLDS:
        others=sorted(set(FOLDS)-{held})
        mask=outer.family==held
        held_ids=set(outer.loc[mask,'id'])
        training=[]
        for source_family,test_family in [others,others[::-1]]:
            model=json.loads((source/(source_family+'.json')).read_text())
            raw=read(source/('from_'+source_family+'.csv'))
            q=stack(raw[raw.family==test_family],labels)
            assert set(model['training']).isdisjoint(held_ids|set(q.id))
            assert set(q.id).isdisjoint(held_ids) and (q.panel=='original').all()
            training.append(q)
        tr=pd.concat(training,ignore_index=True)
        assert set(tr.id)==set(outer.loc[~mask&(outer.panel=='original'),'id'])
        params=calibrate(tr)
        for name,(mu,sigma) in params.items():
            outer.loc[mask,name]=exit_probability(outer.loc[mask,'cut'],mu,sigma)
            fits.append(dict(held=held,model=name,mu=mu,sigma=sigma,median_multiplier=2**mu,
                             spread_factor=2**sigma,known=int((tr.status>=0).sum()),unknown=int((tr.status<0).sum())))
        outer.loc[mask,'coarse']=exit_probability(outer.loc[mask,'cut'],*params['survival'],stride=2)
        # Sensitivity to which calibration family is available, no outer labels used.
        for a in training:
            family=a.family.iat[0]
            mu,sigma=calibrate(a)['survival']
            alt=exit_probability(outer.loc[mask,'cut'],mu,sigma)
            for (panel,h),g in outer.loc[mask].assign(alt=alt).groupby(['panel','h']):
                t=g[g.status>=0]
                inner.append(dict(held=held,calibration=family,mu=mu,sigma=sigma,panel=panel,h=h,
                    expected=g.alt.sum(),brier=((t.alt-t.status)**2).mean()))
        (out/(held+'.json')).write_text(json.dumps(dict(held=held,train_ids=sorted(tr.id.unique()),
            params=params,grid=GRID.tolist(),horizons=list(H)),indent=2))
    for name in ['survival','centered','bias_only','coarse']:
        assert np.all(np.diff(outer.pivot(index='row',columns='h',values=name).values,axis=1)>=0)
    # Tables use probability of exit, and expose its complement explicitly.
    outer.rename(columns={'survival':'p_exit'},inplace=True)
    outer['p_survive']=1-outer.p_exit
    outer.to_csv(out/'probabilities.csv',index=False,mode='x')
    pd.DataFrame(fits).to_csv(out/'fit.csv',index=False,mode='x')
    pd.DataFrame(inner).to_csv(out/'transfer.csv',index=False,mode='x')
    print(pd.DataFrame(fits).round(4).to_string(index=False))


def forecast(rows,source,drag=ROOT/'drag-rates-v3',*,details=False):
    """Experimental P(surviving) at 30/90/180 days after issue from prefixes alone.

    details=True exposes both predeclared probability models and support limits.
    Zero or one at a grid boundary is a model limitation, never a guarantee.
    """
    from research.decay_watch import History,history_profiles
    from research.drag_rates import prefix_parameters,event
    import torch
    s,z=prefix_parameters(rows,drag)
    env=History(rows)
    j,frac=env.index(rows)
    days,loc=torch.unique(j,return_inverse=True)
    log=history_profiles(env.log[days[:,None]+torch.arange(-26,1)]).flatten(0,1)
    elapsed=np.array([(r['issue']-r['times'][-1])/86400 for r in rows])[:,None]+np.array(H)
    cut=thresholds(s.numpy(),z.numpy(),elapsed,frac.numpy(),loc.numpy()*185,log.numpy(),
                   env.cos.numpy())
    families=np.array([event(r['cloud']) for r in rows])
    result=np.empty_like(cut,dtype=float)
    centered=np.empty_like(result)
    for family in np.unique(families):
        model=json.loads((Path(source)/(family+'.json')).read_text())
        k=np.flatnonzero(families==family)
        if (model['held']!=family or model['horizons']!=list(H) or model['grid']!=GRID.tolist()
            or not set(model['train_ids']).isdisjoint(rows[i]['id'] for i in k)):
            raise ValueError('Invalid calibration archive')
        result[k]=1-exit_probability(cut[k],*model['params']['survival'])
        centered[k]=1-exit_probability(cut[k],*model['params']['centered'])
    if details:
        return dict(horizons_days=tuple(H),p_survive=result,centered_survival=centered,
                    all_grid_exit=cut==0,no_grid_exit=cut==len(GRID),
                    zero_equilibrium=z[:,1].numpy()==0)
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))

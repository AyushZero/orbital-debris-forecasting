"""Cross-fit conditional residual dispersion with shared historical forcing scenarios."""
import argparse,json
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from research.common_weather import ROOT,Path,MEMBERS
from research.survival_model import FOLDS,H,GRID,exit_probability,read,UNIT
from research.survival_summary import score,KEY


def distribution(p):
    """Equal-path count moments. Conditional independence is a sensitivity assumption."""
    p=np.asarray(p,float)
    if not (p.ndim==2 and p.size and np.isfinite(p).all() and ((p>=0)&(p<=1)).all()):
        raise ValueError('Invalid member probabilities')
    marginal=p.mean(axis=1)
    between=p.sum(axis=0).var()
    within=(p*(1-p)).sum(axis=0).mean()
    independent=(marginal*(1-marginal)).sum()
    return dict(mean_exits=marginal.sum(),common_var=between,conditional_var=within,
                shared_sd=np.sqrt(between+within),independent_sd=np.sqrt(independent))


def calibrate(cuts,labels):
    weights=1/labels.groupby(['family','h']).row.transform('size').to_numpy()
    weights/=weights.sum()
    y=labels.status.to_numpy()
    if not np.isin(y,[0,1]).all():raise ValueError('Censored labels in fit')
    def objective(sigma):
        p=exit_probability(cuts,0.,sigma).mean(1)
        return np.average((p-y)**2,weights=weights)
    res=minimize_scalar(objective,bounds=(.125,1.5),method='bounded')
    if not res.success:raise ArithmeticError(res.message)
    return res.x


def load(source,name):
    with np.load(source/(name+'.npz')) as data:
        rows=data['rows']
        cuts=data['cut']
    assert cuts.shape==(len(rows),3,MEMBERS) and (np.diff(cuts,axis=1)<=0).all()
    return rows,cuts


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    d=read(ROOT/'survival-v1/probabilities.csv').sort_values(['row','h']).reset_index(drop=True)
    assert np.array_equal(d.row,np.repeat(np.arange(len(d)//3),3))
    assert np.array_equal(d.h,np.tile(H,len(d)//3))
    rows,cut=load(source,'outer')
    assert np.array_equal(rows,np.arange(len(rows)))
    cut=cut.reshape(-1,MEMBERS)
    conditional=np.full_like(cut,np.nan,dtype=float)
    d['paths']=(cut<=UNIT).mean(1)
    d['previous_spread']=np.nan
    saved={}
    for held in FOLDS:
        others=sorted(set(FOLDS)-{held})
        test=d.family==held
        ids=set(d.loc[test,'id'])
        training=[]
        trcuts=[]
        for train,val in [others,others[::-1]]:
            k,c=load(source,'from_'+train)
            base=json.loads((ROOT/'survival-grid-v2'/(train+'.json')).read_text())
            q=d.iloc[(k[:,None]*3+np.arange(3)).ravel()]
            mask=(q.family==val)&(q.status>=0)
            assert set(base['training']).isdisjoint(ids|set(q[mask].id))
            assert set(q[mask].id).isdisjoint(ids) and (q.panel=='original').all()
            training.append(q[mask])
            trcuts.append(c.reshape(-1,MEMBERS)[mask.to_numpy()])
        tr=pd.concat(training,ignore_index=True)
        sigma=calibrate(np.vstack(trcuts),tr)
        old=json.loads((ROOT/'survival-v1'/(held+'.json')).read_text())['params']['centered'][1]
        conditional[test]=exit_probability(cut[test],0.,sigma)
        d.loc[test,'previous_spread']=exit_probability(cut[test],0.,old).mean(1)
        saved[held]=dict(sigma=sigma,old=old,train_ids=sorted(tr.id.unique()),known=len(tr))
    d['joint']=conditional.mean(1)
    assert (np.diff(d.joint.to_numpy().reshape(-1,3),axis=1)>=-1e-12).all()
    d['joint_survival']=1-d.joint
    d['no_member_crosses']=(cut==len(GRID)).all(1)
    d['all_members_cross']=(cut==0).all(1)
    np.savez(out/'conditional.npz',prob=conditional)
    (out/'calibration.json').write_text(json.dumps(saved,indent=2))
    d.to_csv(out/'probabilities.csv',mode='x',index=False)
    summary=[]
    moments=[]
    reliability=[]
    for key,g in d.groupby(KEY):
        cell=dict(zip(KEY,key))
        if key[0]=='sync':
            assert g.family.nunique()==1
            moments.append(dict(**cell,**distribution(conditional[g.index])))
        for m in ['centered','p_exit','geometry','paths','previous_spread','joint']:
            # score uses its 'dynamic' comparator for the second paired bound.
            a,b=score(g.assign(dynamic=g.centered),m)
            a={k.replace('dynamic','centered'):v for k,v in a.items()}
            summary.append(dict(**cell,model=m,**a))
            reliability.extend(dict(**cell,model=m,**r) for r in b)
    scores=pd.DataFrame(summary)
    scores.to_csv(out/'scores.csv',mode='x',index=False)
    pd.DataFrame(reliability).to_csv(out/'reliability.csv',mode='x',index=False)
    pd.DataFrame(moments).to_csv(out/'counts.csv',mode='x',index=False)
    cosmos=scores.query("cloud=='cosmos1408' and h==180")
    g=cosmos[cosmos.model=='joint']
    other=d[(d.family!='cosmos1408')&(d.status>=0)]
    diff=((other.joint-other.status)**2-(other.centered-other.status)**2).mean()
    gates=dict(known=bool((g.centered_delta<0).all()),worst=bool((g.centered_high<0).all()),
               bias=bool((g.known_bias.abs()<=.05).all()),others=bool(diff<=0),other_delta=float(diff))
    (out/'gates.json').write_text(json.dumps(gates,indent=2))
    print(gates)
    print(cosmos[['panel','model','brier','known_bias','centered_high','expected_exits']].round(4).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))

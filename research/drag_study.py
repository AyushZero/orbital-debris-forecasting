"""Family-excluded direct rate supervision. Development labels only."""
import argparse,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import torch
from research.drag_rates import features,NAMES,fit,loss,objective_data,predict
from research.decay_audit import BASE,event,FOLDS,parameters,coefficients,moments,memory_exit,evolve
from research.periodic_replay import histories,select,POLICIES,LAUNCH

ROOT=Path('results')
ARMS=('constant','dynamic')


def labels(meta,s):
    w=pd.read_csv(ROOT/'cloud-winding-v2/labels.csv',dtype={'id':str})
    g=w[w.end==1].merge(meta,on=['id','panel'],validate='m:1')
    assert len(g)==(w.end==1).sum() and not g.duplicated(['panel','id','h']).any()
    j=g.row.to_numpy()
    d=g.days.to_numpy()
    np.testing.assert_allclose(g.origin+d*86400,g.epoch,rtol=0,atol=.001)
    md,wd,*_=coefficients(s)
    base=(s[:,3]+s[:,4]).numpy()[j]+((md+wd)*1440).numpy()[j]*d
    n=s[j,5].numpy()
    g['motion_c']=(g.motion/n-1)/(3*d)
    g['phase_c']=(g.phase-base)/(1.5*n*1440*d**2)
    return g


def train(g,x,meta,out,continuous):
    training=g[(g.panel=='original')&(g.consistent==1)]
    audit=[]
    models={}
    for held in FOLDS:
        tr=training[training.family!=held]
        assert set(tr.id).isdisjoint(meta[meta.family==held].id)
        models[held]={}
        for name in ARMS:
            two=name=='dynamic'
            for test in sorted(tr.family.unique()):
                v=tr[tr.family==test]
                w=fit(tr[tr.family!=test],x,two)
                score=loss(w,*objective_data(v,x,two))[0]
                audit.append(dict(held=held,inner=test,model=name,loss=score))
            models[held][name]=fit(tr,x,two).tolist()
        (out/(held+'.json')).write_text(json.dumps(dict(train_ids=sorted(tr.id.unique()),
            basis=NAMES,weights=models[held],continuous=continuous),indent=2))
    a=pd.DataFrame(audit).pivot(index=['held','inner'],columns='model',values='loss')
    a['passes']=a.dynamic<a.constant
    a.to_csv(out/'transfer.csv',mode='x')
    print(a,flush=True)
    return models


def rates(s,x,meta,models):
    ctx=SimpleNamespace(s=s,ids=meta.id.to_numpy(),family=meta.family.to_numpy())
    z={}
    for m in ARMS:
        z[m]=s.new_full((len(s),3),float('nan'))
        for held in FOLDS:
            k=np.flatnonzero(ctx.family==held)
            z[m][k]=predict(x[k],models[held][m])
        assert torch.isfinite(z[m]).all()
    return z


def position(b,z,s,d,q):
    for m,v in z.items():
        p,_,ok=evolve(s,d,v)
        err=np.where(ok.numpy(),np.linalg.norm(p.numpy()-b['reference'][:,:3],axis=1),20000.)
        if m in q:np.testing.assert_allclose(q[m],err,atol=.001,rtol=0)
        q[m]=err
        q[m+'_invalid']=~ok.numpy()
    return q


def score_weekly(groups,models,out,continuous):
    tracks,_=histories(groups)
    tables=[]
    for panel,rows in groups.items():
        lookup={r['id']:r for r in rows}
        for h in (30,90,180):
            q=pd.read_csv(ROOT/f'periodic-v3/{panel}_{h}.csv',dtype={'id':str}).query("policy=='weekly'").copy()
            q['family']=q.cloud.map(event)
            records=[]
            for r in q.itertuples():
                prefix=select(lookup[r.id],tracks.get(r.id,([],{})),h,*POLICIES['weekly'])[0]
                assert abs(r.origin-prefix['times'][-1])<.001
                records.append(dict(prefix,issue=prefix['times'][-1]))
            s,x,_=features(records,continuous=continuous)
            z=rates(s,x,q,models)
            z.update(parameters(records,SimpleNamespace(s=s,ids=q.id.to_numpy(),family=q.family.to_numpy())))
            with np.load(BASE/f'{panel}_{h}d.npz') as b:
                assert np.array_equal(q.id,b['ids'])
                tables.append(position(b,z,s,s.new_tensor(q.lead.to_numpy()),q))
    pd.concat(tables).to_csv(out/'weekly.csv',index=False,mode='x')


@torch.no_grad()
def run(out,legacy_motion=False):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    groups={p:json.loads((BASE/(p+'.json')).read_text()) for p in ['original','sync']}
    rows=[{k:r[k] for k in ['id','times','history','cloud','issue']} for records in groups.values() for r in records]
    assert set(r['cloud'] for r in rows)==set(LAUNCH)
    meta=pd.DataFrame([dict(id=r['id'],panel=p,cloud=r['cloud'],family=event(r['cloud']),
        origin=r['times'][-1],issue=r['issue']) for p,records in groups.items() for r in records])
    meta['row']=np.arange(len(meta))
    s,x,raw=features(rows,continuous=not legacy_motion)
    g=labels(meta,s)
    models=train(g,x,meta,out,not legacy_motion)
    z=rates(s,x,meta,models)
    z.update(parameters(rows,SimpleNamespace(s=s,ids=meta.id.to_numpy(),family=meta.family.to_numpy())))
    from research.cloud_memory import inputs
    neutral=z['shared'].clone()
    neutral[:,0]=inputs(rows)[2][:,0]
    z['neutral']=neutral
    for i,m in enumerate(NAMES):meta[m]=raw[:,i]
    for m,v in z.items():
        meta[m+'_start'],meta[m+'_end'],meta[m+'_tau']=v.numpy().T
        d=s.new_tensor(g.days.to_numpy())
        change,phase=moments(v[g.row.to_numpy()],d)
        g[m+'_motion']=(change/d).numpy()
        g[m+'_phase']=(2*phase/d**2).numpy()
    meta.to_csv(out/'prefix.csv',index=False,mode='x')
    g.to_csv(out/'rates.csv',index=False,mode='x')
    old=pd.read_csv(ROOT/'decay-audit-v3/objects.csv',dtype={'id':str})
    exits=[]
    tables=[]
    for (panel,h),a in old.groupby(['panel','h']):
        sub=meta[meta.panel==panel]
        assert np.array_equal(a.id,sub.id)
        k=sub.row.to_numpy()
        d=s.new_tensor(h+(sub.issue-sub.origin).to_numpy()/86400)
        e=a[['id','panel','cloud','h','status','matched']].copy()
        for m,v in z.items():
            e[m]=memory_exit(s[k],v[k],d)
            if m in a:assert np.array_equal(e[m],a[m])
        exits.append(e)
    pd.concat(exits).to_csv(out/'exits.csv',index=False,mode='x')
    for panel in groups:
        for h in sorted(g.h.unique()):
            with np.load(BASE/f'{panel}_{h}d.npz') as b:
                q=meta[meta.panel==panel].set_index('id').loc[b['ids']].reset_index()
                q=q[['id','panel','cloud','origin','row']].copy()
                q['h']=h
                k=q.row.to_numpy()
                d=s.new_tensor((b['times']-q.origin.to_numpy())/86400)
                q['lead']=d.numpy()
                sg=b['sgp4']
                q['sgp4_invalid']=sg[:,6]!=1
                q['sgp4']=np.where(q.sgp4_invalid,20000.,np.linalg.norm(sg[:,:3]-b['reference'][:,:3],axis=1))
                tables.append(position(b,{m:v[k] for m,v in z.items()},s[k],d,q))
    fixed=pd.concat(tables)
    for m in ['shared','regression','sgp4']:
        keys=['panel','id','h']
        ref=old.loc[old.matched,keys+[m+'_km']].merge(fixed[keys+[m]],on=keys,validate='1:1')
        assert len(ref)==16102
        np.testing.assert_allclose(ref[m],ref[m+'_km'],atol=.001,rtol=0)
    fixed.to_csv(out/'fixed.csv',index=False,mode='x')
    print('fixed verified',len(fixed),flush=True)
    score_weekly(groups,models,out,not legacy_motion)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--legacy-motion',action='store_true')
    run(**vars(cli.parse_args()))

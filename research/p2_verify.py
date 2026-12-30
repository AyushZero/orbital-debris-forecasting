"""Independent cross-check of paired membership, score arithmetic and archived forecasts."""
import json,hashlib,sys,platform
from pathlib import Path
import numpy as np
import pandas as pd
from research.p1_score import ROOT,REF,FINE,OUT,MODELS,H,FAMILIES,SURV
from research.p1_replay import ARCHIVE,REG,event
from research.exposure_score import MAIN
from research.pass_inputs import BASE
from research.observed_members import OUT as PREVIOUS

CHECK=ROOT.parent/'p2-check-v1'
LOC=np.arange(48)*4+np.arange(48)%4

def load(folder,m,k='fixed'):
    with np.load(folder/(m+'.npz')) as z:
        keys=z['ids'][z['ok']]
        assert len(set(keys))==len(keys)==z[k].shape[1]
        return pd.Index(keys),z[k][:,:,1]

def verify_archives():
    rows=[]
    original=json.loads((BASE/'original.json').read_text())
    for g in FAMILIES:
        training={r['id'] for r in original if event(r['cloud'])!=g and r['targets']}
        for path in (ARCHIVE,REG):
            assert training==set(json.loads((path/(g+'.json')).read_text())['ids'])
        for h in H:
            cell=f'{g}_{h}'
            for m in ('sgp4','regression','shared','all'):
                current,old=(REF,PREVIOUS) if m=='all' else (ROOT,MAIN)
                with np.load(current/cell/(m+'.npz')) as a,np.load(old/cell/(m+'.npz')) as b:
                    ix=pd.Index(a['ids']).get_indexer(b['ids'])
                    assert len(ix)==len(a['ids']) and min(ix)>=0
                    np.testing.assert_array_equal(a['ok'][ix],b['ok'])
                    loc=pd.Index(a['ids'][a['ok']]).get_indexer(b['ids'][b['ok']])
                    err={}
                    for k in ('fixed','mixed'):
                        err[k]=abs(a[k][:,loc]-b[k]).max()
                        assert err[k]<1e-9,(cell,m,k,err)
                    rows.append(dict(cell=cell,model=m,**err))
    return pd.DataFrame(rows)

def verify_scores():
    d=pd.read_csv(OUT/'scores.csv',float_precision='round_trip')
    checks=[]
    for g in FAMILIES:
        for h in H:
            cell=f'{g}_{h}'
            subset=d[(d.family==g)&(d.h==h)&(d.radius==150)&(d.width==.25)]
            off=json.loads((REF/cell/'offset.json').read_text())
            scores={}
            for fine in (False,True):
                folder=(FINE if fine else ROOT)/cell
                ref,y=load(REF/cell,'fine' if fine else 'all')
                keys={k for k in ref if abs(off[k])<=.25}
                models={}
                for m in MODELS:
                    for kind in ('mixed','fixed'):
                        idx,x=load(folder,m,kind)
                        models[m+'_'+kind]=(idx,x)
                        keys.intersection_update(idx)
                keys=sorted(keys)
                if fine:assert keys==original_keys
                else:original_keys=keys
                target=y[:,ref.get_indexer(keys)].sum(axis=1)
                for name,(idx,x) in models.items():
                    estimate=x[:,idx.get_indexer(keys)].sum(axis=1)
                    error=estimate-target
                    q=subset[(subset.panel==('fine' if fine else 'matched'))&(subset.name==name)]
                    assert len(q)==1 and q.n.item()==len(keys)
                    np.testing.assert_allclose([np.mean(abs(error)),np.linalg.norm(error)/np.sqrt(len(error))],
                        [q.mae.item(),q.rmse.item()],rtol=1e-11,atol=1e-13)
                    scores[name,fine]=abs(error if fine else error[LOC]).mean()
            for name in models:
                checks.append(dict(family=g,h=h,n=len(keys),name=name,coarse=scores[name,False],
                                   fine=scores[name,True],change=scores[name,True]-scores[name,False]))
    return pd.DataFrame(checks)

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def manifest(out):
    paths=[BASE/'sync.json',BASE/'original.json',SURV/'probabilities.csv',Path('data/clean/index.json')]
    paths.extend(p/(g+'.json') for g in FAMILIES for p in (ARCHIVE,REG))
    for root in (ROOT,FINE,REF,OUT,out):
        paths.extend(p for p in root.rglob('*') if p.is_file() and p.name!='manifest.json')
    paths.extend(Path('research')/(s+'.py') for s in ('p1_replay','p1_score','p2_reference','p2_conflicts','p2_verify',
        'cloud_memory','native_elements','periodic_replay','pass_replay','exposure_replay','exposure_score',
        'cloud_exposure','decay_audit','attribution','exposure_audit'))
    import torch,scipy,numba,sgp4
    hashes={str(p):digest(p) for p in paths}
    info=dict(platform=platform.platform(),python=sys.version,
        versions={m.__name__:m.__version__ for m in (torch,scipy,numba,sgp4,np,pd)},files=hashes)
    with (out/'manifest.json').open('x') as f:json.dump(info,f,indent=2)
    print('manifest',len(hashes))

def run():
    a=verify_archives()
    print('maximum replay residuals',a[['fixed','mixed']].max())
    b=verify_scores()
    print('max resolution change',abs(b.change).max())
    print(b[b.h>30].groupby('name')[['coarse','fine']].mean())
    CHECK.mkdir(exist_ok=False)
    a.to_csv(CHECK/'archive.csv',index=False)
    b.to_csv(CHECK/'resolution.csv',index=False)
    manifest(CHECK)
if __name__=='__main__':run()

"""One matched linear-logit control. Development data only."""
import json,time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn
from research.cloud_memory import Memory,inputs,event,evolve
from research.cloud_memory_train import OUT as ARCHIVE,BASE,SEEDS,training_data,objective

OUT=Path('results/attribution-v1')
FOLDS=('fengyun','both2009','cosmos1408')
H=(30,90,180)

class Affine(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear=nn.Linear(11,2,dtype=torch.double)
        nn.init.zeros_(self.linear.weight)
        nn.init.zeros_(self.linear.bias)

    def forward(self,x):
        logits=self.linear(x)
        # Memory.shared ignores the third (adaptive-tau) output.
        return torch.nn.functional.pad(logits,(0,1))

def regression():
    m=Memory('shared')
    m.net=Affine()
    return m

def save(name,rows):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,mode='x')

def fit(panels):
    models={}
    records=[]
    for fold in FOLDS:
        train=[r for r in panels['original'] if event(r['cloud'])!=fold and r['targets']]
        ids=sorted({r['id'] for r in train})
        old=json.loads((ARCHIVE/(fold+'.json')).read_text())
        assert ids==old['ids'] and len(old['nets']['shared'])==len(SEEDS)
        assert set(ids).isdisjoint(r['id'] for rows in panels.values() for r in rows if event(r['cloud'])==fold)
        (mu,sd),(x,a,*targets)=training_data(train)
        for t,key in [(mu,'mu'),(sd,'sd')]:
            torch.testing.assert_close(t,t.new_tensor(old[key]),rtol=0,atol=0)
        saved=dict(ids=ids,mu=old['mu'],sd=old['sd'],weights=[])
        nets=[]
        for seed in SEEDS:
            torch.manual_seed(seed)
            net=regression()
            control=Memory('shared')
            torch.testing.assert_close(net(x,a),control(x,a),rtol=0,atol=0)
            opt=torch.optim.AdamW(net.parameters(),lr=.015)
            tic=time.monotonic()
            for step in range(50):
                opt.zero_grad()
                loss=objective(net(x,a),*targets)
                if step==0:start=float(loss.detach())
                loss.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
                opt.step()
            duration=time.monotonic()-tic
            control.load_state_dict({k:x.new_tensor(v) for k,v in old['nets']['shared'][seed].items()})
            with torch.no_grad():
                z=net(x,a)
                q=control(x,a)
                records.append(dict(fold=fold,seed=seed,n=len(ids),seconds=duration,initial=start,
                    regression=float(objective(z,*targets)),shared=float(objective(q,*targets)),
                    regression_tau=float(z[0,2]),shared_tau=float(q[0,2])))
            saved['weights'].append({k:v.tolist() for k,v in net.state_dict().items()})
            nets.append((net.eval(),control.eval()))
        assert all(w==saved['weights'][0] for w in saved['weights'])
        with (OUT/f'{fold}.json').open('x') as f:json.dump(saved,f,allow_nan=False)
        models[fold]=(mu,sd,nets)
    save('fits',records)
    return models

@torch.no_grad()
def score(panel,rows,models):
    s,x,a=inputs(rows)
    params=x.new_full((2,5,len(rows),3),float('nan'))
    for fold,(mu,sd,nets) in models.items():
        k=[i for i,r in enumerate(rows) if event(r['cloud'])==fold]
        X=((x[k]-mu)/sd).clamp(-4,4)
        for j,pair in enumerate(nets):
            for i,net in enumerate(pair):params[i,j,k]=net(X,a[k])
    assert torch.isfinite(params).all()
    original=pd.read_csv(ARCHIVE/f'{panel}_scores.csv',dtype={'id':str})
    out=[]
    for h in H:
        k=[i for i,r in enumerate(rows) if str(h) in r['targets']]
        df=original[original.h==h].copy()
        path=f'{panel}_{h}d.npz'
        with np.load(BASE/path) as data,np.load(ARCHIVE/path) as old:
            assert data['ids'].tolist()==old['ids'].tolist()==df.id.tolist()==[rows[i]['id'] for i in k]
            np.testing.assert_array_equal(data['times'],old['times'])
            d=(data['times']-np.array([rows[i]['times'][-1] for i in k]))/86400
            np.testing.assert_allclose(d,df.days,atol=1e-9,rtol=0)
            df=df[['id','cloud','h','days','fixed','static','sgp4','shared']].assign(panel=panel)
            methods={'regression':params[0].mean(0),'shared':params[1].mean(0)}
            methods.update({f'seed{seed}':params[1,seed] for seed in SEEDS})
            for name,z in methods.items():
                p,v,valid=evolve(s[k],s.new_tensor(d),z[k])
                good=valid.numpy()&np.isfinite(p.numpy()).all(1)&np.isfinite(v.numpy()).all(1)
                err=np.where(good,np.linalg.norm(p.numpy()-data['reference'][:,:3],axis=1),20000.)
                if name=='shared':
                    np.testing.assert_array_equal(good,old['shared'][:,6].astype(bool))
                    np.testing.assert_allclose(err,df.shared,atol=1e-5,rtol=0)
                else:df[name]=err
                if name in ('shared','regression'):df[name+'_failed']=~good
            out.append(df)
    return pd.concat(out,ignore_index=True)

def main():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=False)
    panels={p:json.loads((BASE/f'{p}.json').read_text()) for p in ['original','sync']}
    models=fit(panels)
    df=pd.concat([score(p,rows,models) for p,rows in panels.items()],ignore_index=True)
    assert len(df)==16102 and not df.duplicated(['panel','id','h']).any()
    save('paired',df)
    print(len(df),'matched rows, shared replay verified')

if __name__=='__main__':main()

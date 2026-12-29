"""Known-outcome survival metrics and sharp per-horizon paired bounds for unknowns."""
import argparse,json
import numpy as np
import pandas as pd
from research.survival_grid import Path,GRID,read

KEY=['panel','cloud','h']
MODELS=['geometry','dynamic','control','shared','p_exit','centered','bias_only','coarse']


def paired_bounds(y,p,base):
    """Range of Brier(new)-Brier(base) over assignments of the SAME missing labels."""
    if not np.isin(y,[-1,0,1]).all():raise ValueError('Invalid status')
    zero=p**2-base**2
    one=(1-p)**2-(1-base)**2
    known=np.where(y==1,one,zero)
    return tuple(np.where(y<0,op(zero,one),known).mean() for op in [np.minimum,np.maximum])


def score(g,model):
    y=g.status.to_numpy()
    p=g[model].to_numpy(float)
    if not np.isfinite(p).all() or not ((0<=p)&(p<=1)).all():raise ValueError('Invalid probabilities')
    valid=y>=0
    labels=y[valid]
    prob=p[valid]
    n=len(g)
    early=int(labels.sum())
    unknown=int((~valid).sum())
    bins=np.minimum(9,(10*p).astype(int))
    table=[]
    ece=0.
    for j in range(10):
        k=bins==j
        use=k&valid
        if not k.any():continue
        a=int((y[k]==1).sum())
        u=int((y[k]<0).sum())
        if use.any():ece+=abs((p[use]-y[use]).sum())
        table.append(dict(bin=j,n=int(k.sum()),known=int(use.sum()),avg_exit=p[k].mean(),
                    avg_exit_known=p[use].mean() if use.any() else np.nan,
                    observed_known=a/use.sum() if use.any() else np.nan,low=a/k.sum(),high=(a+u)/k.sum()))
    # Coverage bounds are independent of any independence assumption on fragments.
    record=dict(n=n,known=len(labels),early=early,unknown=unknown,expected_exits=p.sum(),
                expected_survivors=n-p.sum(),min_survivors=n-early-unknown,max_survivors=n-early,
                brier=np.mean((prob-labels)**2),known_bias=np.mean(prob-labels),ece=ece/len(labels),
                missed_50=int(((prob<.5)&(labels==1)).sum()),false_50=int(((prob>=.5)&(labels==0)).sum()),
                wrong_certain=int(((prob==0)&(labels==1)|(prob==1)&(labels==0)).sum()),
                middle=int(((p>=.1)&(p<=.9)).sum()))
    for m in ['geometry','dynamic']:
        base=g[m].to_numpy(float)
        record[m+'_low'],record[m+'_high']=paired_bounds(y,p,base)
        record[m+'_delta']=record['brier']-np.mean((base[valid]-labels)**2)
    return record,table


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    d=read(source/'probabilities.csv')
    assert len(d)==25365 and not d.duplicated(['row','h']).any()
    assert np.allclose(d.p_exit+d.p_survive,1)
    rows=[]
    reliability=[]
    support=[]
    rng=np.random.default_rng(431)
    for key,g in d.groupby(KEY):
        cell=dict(zip(KEY,key))
        support.append(dict(**cell,n=len(g),no_exit=int((g.cut==len(GRID)).sum()),
                            always_exit=int((g.cut==0).sum()),
                            missed_above_grid=int(((g.cut==len(GRID))&(g.status==1)).sum()),
                            false_below_grid=int(((g.cut==0)&(g.status==0)).sum()),
                            max_coarse_change=(g.coarse-g.p_exit).abs().max()))
        q=g[g.status>=0]
        if key[-1]==180:
            sample=rng.integers(len(q),size=(1000,len(q)))
        for m in MODELS:
            rec,table=score(g,m)
            if key[-1]==180 and m in ('p_exit','centered'):
                delta=(q[m].to_numpy()-q.status.to_numpy())**2-(q.geometry.to_numpy(float)-q.status.to_numpy())**2
                rec['bootstrap_lo'],rec['bootstrap_hi']=np.quantile(delta[sample].mean(1),[.025,.975])
            rows.append(dict(**cell,model=m,**rec))
            reliability.extend(dict(**cell,model=m,**r) for r in table)
    scores=pd.DataFrame(rows)
    scores.to_csv(out/'scores.csv',index=False,mode='x')
    pd.DataFrame(reliability).to_csv(out/'reliability.csv',index=False,mode='x')
    pd.DataFrame(support).to_csv(out/'support.csv',index=False,mode='x')
    gates={}
    other=d[(d.cloud!='cosmos1408')&(d.status>=0)]
    for m in ['p_exit','centered','bias_only']:
        g=scores[(scores.cloud=='cosmos1408')&(scores.h==180)&(scores.model==m)]
        assert len(g)==2
        delta=((other[m]-other.status)**2-(other.geometry.astype(float)-other.status)**2).mean()
        gates[m]=dict(cosmos_known=bool((g.geometry_delta<0).all()),cosmos_worst=bool((g.geometry_high<0).all()),
            cosmos_bias=bool((abs(g.known_bias)<=.05).all()),other_nonworse=bool(delta<=0),other_delta=float(delta))
    (out/'gates.json').write_text(json.dumps(gates,indent=2))
    print(gates)
    print(scores.query("cloud=='cosmos1408' and h==180 and model in ['geometry','p_exit','centered']")[
        ['panel','model','brier','known_bias','ece','expected_exits','geometry_low','geometry_high','bootstrap_lo','bootstrap_hi']
        ].round(4).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))

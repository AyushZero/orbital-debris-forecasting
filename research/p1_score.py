"""P1 paired comparisons. Unmatched aggregate totals are support diagnostics only."""
import json
import numpy as np
import pandas as pd
from research.p1_replay import ROOT,MODELS,H,FAMILIES,probes
from research.p2_reference import REF
from research.exposure_score import read,take,SURV,summary,counts,RADII
from research.exposure_audit import conditional_rank

OUT=ROOT.parent/'p1-score-v1'
FINE=ROOT.parent/'p2-fine-v1'
WIDTHS=(.25,1.,3.)

def gate(d,candidate,control):
    q=d[(d.h>30)&(d.radius==150)&(d.panel=='matched')]
    def select(name):
        a=q[q.name==name].set_index(['width','family','h'],verify_integrity=True)
        if len(a)!=18:raise ValueError('Incomplete comparison')
        return a.sort_index()
    a,b=map(select,(candidate,control))
    if not a.index.equals(b.index):raise ValueError('Different cells')
    x,y=a.loc[.25],b.loc[.25]
    gain=1-x.mae.mean()/y.mae.mean()
    wins=int((x.mae<y.mae).sum())
    worst=(x.mae.groupby(level=0).mean()/y.mae.groupby(level=0).mean()-1).max()
    rmse=x.rmse.mean()/y.rmse.mean()-1
    rank=(x.within-y.within).mean()
    wide=[1-a.loc[w].mae.mean()/b.loc[w].mae.mean() for w in (1.,3.)]
    return dict(candidate=candidate,control=control,gain=gain,wins=wins,worst=worst,rmse_change=rmse,
        rank_change=rank,day=wide[0],three=wide[1],
        passed=gain>=.05 and wins>=4 and worst<=.05 and min(wide)>=0 and rmse<=.05 and rank>=-.02)

def run(out=OUT):
    out.mkdir(exist_ok=False)
    summary_rows=[]; coverage=[]; raw=[]
    surv=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    flagged=set(json.loads((REF/'audit.json').read_text())['mismatches'])
    for g in FAMILIES:
        for h in H:
            cell=f'{g}_{h}'
            tab=surv[(surv.panel=='sync')&(surv.h==h)&(surv.family==g)].set_index('id',verify_integrity=True)
            offset=pd.Series(json.loads((REF/cell/'offset.json').read_text())).abs()
            for fine in (False,True):
                grid=probes()
                if fine:grid=grid[np.arange(48)*4+np.arange(48)%4]
                b=read(REF/cell,'fine' if fine else 'all')
                if not fine:
                    extra=read(REF/cell,'extra')
                    assert not set(extra['ids'])&set(tab.index)
                models={m:read((FINE if fine else ROOT)/cell,m) for m in MODELS}
                common=tab.index
                for a in models.values():
                    if not a['ids'].isin(tab.index).all():raise ValueError('Wrong IDs')
                    common=common.intersection(a['ids'])
                for width in ((.25,) if fine else WIDTHS):
                    ref=b['ids'][offset.loc[b['ids']].values<=width]
                    matched=common.intersection(ref)
                    issued=tab.index.intersection(ref)
                    if not fine:
                        coverage.append(dict(family=g,h=h,width=width,issued=len(tab),reference=len(ref),
                            matched=len(matched),visible=len(issued),flagged=len(set(matched)&flagged),
                            **{m:len(a['ids']) for m,a in models.items()}))
                    cases=[('fine',matched)] if fine else [('matched',matched),('clean',matched.difference(flagged)),
                        ('issued',issued),('extended',ref)]
                    for panel,keys in cases:
                        truth=counts(b['fixed'][:,take(b,keys)])
                        paired=panel in ('matched','clean','fine')
                        values={}
                        for m,a in models.items():
                            loc=take(a,keys) if paired else slice(None)
                            for k in ('fixed','mixed'):
                                f=a[k][:,loc]
                                suffix=m+'_'+k
                                add=counts(extra[k]) if panel=='extended' else 0.
                                values[suffix]=counts(f)+add
                                if not paired:
                                    values[suffix+'_surv']=counts(f,1-tab.loc[a['ids'],'centered'])+add
                        base=dict(family=g,h=h,width=width,panel=panel)
                        raw.append(pd.DataFrame(dict(**base,probe=np.repeat(np.arange(len(grid)),3),
                            radius=np.tile(RADII,len(grid)),truth=truth.ravel(),**{k:v.ravel() for k,v in values.items()})))
                        for name,x in values.items():
                            for j,r in enumerate(RADII):
                                summary_rows.append(dict(**base,name=name,radius=r,n=len(keys),
                                    within=conditional_rank(x[:,j],truth[:,j],grid[:,0]),**summary(x[:,j],truth[:,j])))
            print(cell,flush=True)
    d=pd.DataFrame(summary_rows)
    d.to_csv(out/'scores.csv',index=False)
    pd.DataFrame(coverage).to_csv(out/'coverage.csv',index=False)
    pd.concat(raw).to_csv(out/'probes.csv.gz',index=False)
    gates=[gate(d,'shared_mixed',m+'_mixed') for m in MODELS[:-1]]
    gates.extend(gate(d,m+'_mixed',m+'_fixed') for m in MODELS)
    result=pd.DataFrame(gates)
    result.to_csv(out/'gates.csv',index=False)
    print(result.round(5).to_string(index=False))
    print(d.query('panel=="matched" and radius==150 and width==.25').groupby(['name','h']).mae.mean().unstack())
if __name__=='__main__':run()

"""Paired comparisons and feasibility bounds for the development drag study."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from research.drag_rates import NAMES

BASE=['shared','regression','constant','dynamic']
ARMS=BASE+['neutral','msafe','projected','retrospective']
GROUP=['panel','cloud','h']


def limits(prefix):
    # Substitute median for unavailable motion/phase as in the inference path.
    x=prefix[list(NAMES)].clip(lower=0).to_numpy()
    x=np.where(np.isfinite(x),x,x[:,1:2])
    return np.column_stack([x.min(1),x.max(1)])


def run(source,weather,out):
    out.mkdir(parents=True,exist_ok=False)
    def read(path):return pd.read_csv(path,dtype={'id':str})
    prefix=read(source/'prefix.csv')
    bounds=limits(prefix)
    rates=read(weather/'rates.csv')
    assert np.array_equal(prefix.id.to_numpy()[rates.row],rates.id)
    rng=np.random.default_rng(1909)
    rows=[]
    for setting,path,arms in [('fixed',weather,ARMS),('weekly',source,BASE)]:
        for key,g in read(path/(setting+'.csv')).groupby(GROUP):
            for m in [*arms,'sgp4']:
                x=g[m].to_numpy()
                assert np.isfinite(x).all()
                row=dict(zip(GROUP,key))
                row.update(mode=setting,model=m,n=len(x),median=np.median(x),p90=np.quantile(x,.9),
                           invalid=int(g[m+'_invalid'].sum()),wins_shared=(x<g.shared).mean(),
                           wins_sgp4=(x<g.sgp4).mean())
                if key[-1]==180 and m in ('dynamic','constant','msafe','projected'):
                    ix=rng.integers(len(x),size=(1000,len(x)))
                    for ref in ['shared','sgp4']:
                        delta=np.median(x[ix],1)-np.median(g[ref].to_numpy()[ix],1)
                        row[ref+'_lo'],row[ref+'_hi']=np.quantile(delta,[.025,.975])
                rows.append(row)
    positions=pd.DataFrame(rows)
    positions.to_csv(out/'positions.csv',index=False,mode='x')
    diagnostics=[]
    for key,g in rates.groupby(GROUP):
        for field in ['motion','phase']:
            q=g[np.isfinite(g[field+'_c'])&(g.consistent==1)]
            y=q[field+'_c'].to_numpy()
            j=q.row.to_numpy()
            lo,hi=bounds[j].T
            n=q.motion.to_numpy()/(1+3*q.days.to_numpy()*q.motion_c.to_numpy())
            scale=1.5*n*1440*q.days.to_numpy()**2/(2*np.pi)
            for m in ARMS:
                x=q[m+'_'+field].to_numpy()
                err=x-y
                pos=y>0
                row=dict(zip(GROUP,key))
                row.update(field=field,model=m,n=len(q),excluded=len(g)-len(q),
                    above=int((y>hi).sum()),below=int((y<lo).sum()),positive=int(pos.sum()),
                    median_ratio=np.median(x[pos]/y[pos]) if pos.any() else np.nan,
                    bias_micro=np.median(err)*1e6,mae50_micro=np.median(abs(err))*1e6,
                    mae90_micro=np.quantile(abs(err),.9)*1e6)
                if field=='phase':
                    row.update(median_abs_turns=np.median(abs(err)*scale),
                        within_quarter_turn=np.mean(abs(err)*scale<.25),
                        outside_quarter_turn_even_best=int((np.maximum(lo-y,y-hi)*scale>.25).sum()))
                diagnostics.append(row)
    pd.DataFrame(diagnostics).to_csv(out/'rates.csv',index=False,mode='x')
    exits=[]
    for key,g in read(weather/'exits.csv').groupby(GROUP):
        for m in ARMS:
            row=dict(zip(GROUP,key))
            row.update(model=m,n=len(g),missed=int(((g.status==1)&(g[m]==0)).sum()),
                       false_exit=int(((g.status==0)&(g[m]==1)).sum()),unknown=int((g.status<0).sum()))
            exits.append(row)
    exits=pd.DataFrame(exits)
    exits.to_csv(out/'survival.csv',index=False,mode='x')
    p=positions.query("mode=='fixed' and h==180")
    def index(df,m):return df[df.model==m].set_index(GROUP).sort_index()
    shared=index(p,'shared')
    sg=index(p,'sgp4')
    assert len(shared)==8
    gates={}
    for m in ['constant','dynamic','msafe','projected']:
        q=index(p,m)
        sel=q.index.get_level_values('cloud')=='cosmos1408'
        gates[m]=dict(better_medians=int((q['median']<shared['median']).sum()),
            nonworse_p90=int((q.p90<=shared.p90).sum()),beats_cosmos_sgp4=int((q['median'][sel]<sg['median'][sel]).sum()),
            invalid_ok=bool((q.invalid<=shared.invalid).all()),
            false_ok=bool((index(exits,m).false_exit<=index(exits,'shared').false_exit).all()))
    results=dict(gates=gates,zero_start=int((prefix.shared_start==0).sum()),
                 missing_curvature=int(prefix.curvature.isna().sum()),
                 transfer_passes=int(read(source/'transfer.csv').passes.sum()))
    print(results)
    (out/'checks.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['source','weather','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))

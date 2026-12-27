"""Common outcome accounting on historical development panels. No candidate data."""
import pandas as pd
import numpy as np
import json
from research.r3_train import ROOT,H,FOLDS,MODES,cache
from research.cloud_panel import OUT as BASE
from research.cloud_cal_audit import shape,load
from research.cloud_benchmark import errors,summary

AUX=('least_squares','boost','transformer')
NAMES=(*MODES,'empty','shuffled',*AUX)
REF=('sgp4','fixed','adaptive','shared','calibrated','trend','joint','density','encoder')
def write(data,name):
    pd.DataFrame(data).to_csv(ROOT/(name+'.csv'),mode='x',index=False)

def main():
    c=cache()
    scores=[]; objects=[]; exits=[]; phase=[]; geo=[]
    old=pd.read_csv(ROOT.parent/'r12-v1/objects.csv',dtype={'id':str})
    for h in H:
        state={n:np.zeros((len(c.ids),7)) for n in NAMES}
        for fold in FOLDS:
            expected=np.flatnonzero(c.family==fold)
            with np.load(ROOT/f'{fold}_aux.npz') as a:
                assert np.array_equal(expected,a['ix'])
                for n in AUX:state[n][expected]=a[f'{n}_{h}']
            for mode in (*MODES,'empty','shuffled'):
                with np.load(ROOT/f'{fold}_{mode}_{h}.npz') as a:
                    assert np.array_equal(expected,a['ix'])
                    state[mode][expected]=a['states']
                    for sync,panel in enumerate(('original','sync')):
                        k=c.sync[expected]==sync
                        ids=expected[k]
                        if mode in ('legacy','exposure','decay','peer'):
                            status=c.status[ids,H.index(h)]
                            live=a['live'][k]
                            exits.append(dict(h=h,fold=fold,panel=panel,model=mode,early=sum(status==1),
                                detected=sum((status==1)&~live),later=sum(status==0),false_exit=sum((status==0)&~live),
                                censored=sum(status<0),total_exit=sum(~live)))
                        if fold!='cosmos1408' or mode in ('empty','shuffled'):continue
                        truth=pd.read_csv(ROOT.parent/f'r12-v1/motion2_{panel}.csv',dtype={'id':str})
                        truth=truth[truth.h==h].set_index('id').loc[c.ids[ids]]
                        angles,n,valid=a['phase'][k].T
                        for i,key in enumerate(c.ids[ids]):
                            r=truth.iloc[i]
                            if not np.isfinite(r.base_turn_error):continue
                            phase.append(dict(panel=panel,h=h,id=key,model=mode,valid=int(valid[i]),
                                base=r.base_turn_error,rate_base=r.base_n_deg_day,
                                turns=angles[i]-r.turn if valid[i] else np.nan,
                                rate=(n[i]-r.target_n)*1440*360/(2*np.pi) if valid[i] else np.nan))
        for sync,panel in enumerate(('original','sync')):
            dd=old[(old.h==h)&(old.panel==panel)].reset_index(drop=True)
            lookup={c.ids[i]:i for i in np.where(c.sync==sync)[0]}
            ix=np.array([lookup[i] for i in dd.id])
            ids,q,controls,_,_=load(panel,h)
            assert np.array_equal(dd.id,ids)
            forecasts={n:x[ix] for n,x in state.items() if sync or n!='shuffled'}
            forecasts.update({n:controls[n] for n in ('sgp4','fixed','calibrated')})
            err={n:errors(a[:,:3],a[:,3:6],a[:,6].astype(bool),q[:,:3],q[:,3:]) for n,a in forecasts.items()}
            for n in ('sgp4','fixed','calibrated'):np.testing.assert_allclose(err[n]['km'],dd[n])
            out=dd[['id','cloud','panel','h',*REF]].copy()
            for n,e in err.items():
                out[n]=e['km']
                assert np.isfinite(e['km']).all()
            objects.append(out)
            stable=np.logical_and.reduce([~err[n]['failed'] for n in (*MODES,'sgp4','calibrated','fixed')])
            for n,e in err.items():
                for name in ['all','both2009',*sorted(dd.cloud.unique())]:
                    idx=np.ones(len(ix),bool) if name=='all' else c.family[ix]==name if name=='both2009' else dd.cloud.values==name
                    scores.append(dict(panel=panel,h=h,model=n,cloud=name,**summary(e,err['sgp4']['km'],idx)))
                    if sync and name not in ('all','both2009') and n in (*MODES,'sgp4','calibrated','fixed'):
                        m=idx&stable
                        geo.append(dict(h=h,model=n,cloud=name,n=m.sum(),**shape(forecasts[n][m],q[m])))
    obj=pd.concat(objects)
    assert len(obj)==16102
    write(obj,'objects')
    write(scores,'scores')
    write(exits,'decay')
    write(geo,'geometry')
    write(phase,'phase')
    p=pd.DataFrame(phase)
    agg=[]
    for (panel,h,n),g in p.groupby(['panel','h','model']):
        sub=g[g.valid==1]
        agg.append(dict(panel=panel,h=h,model=n,count=len(g),valid=len(sub),base=sub.base.abs().median(),
            turns=sub.turns.abs().median(),rate_bias=sub.rate.median(),base_rate_bias=sub.rate_base.median(),
            rate=sub.rate.abs().median(),rate_base=sub.rate_base.abs().median()))
    write(agg,'phase_summary')
    d=pd.DataFrame(scores)
    # Mean of the three event medians, not median of medians.
    cells=d[d.cloud.isin(['both2009','cosmos1408','fengyun'])].groupby(['model','panel','h'])['median'].mean()
    write(cells.reset_index(),'events')
    fitrows=[]
    for fold in FOLDS:
        for mode in MODES:
            for seed in range(5):
                r=json.loads((ROOT/f'{fold}_{mode}_{seed}.json').read_text())
                fitrows.append({k:r[k] for k in ('fold','mode','seed','chosen','seconds')})
    write(fitrows,'fits')
if __name__=='__main__':main()

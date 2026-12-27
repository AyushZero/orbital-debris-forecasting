"""Read-only cross-checks on experiments, write new audit summaries once."""
import hashlib,json
import numpy as np
import pandas as pd
from research.r12_inventory import OUT,RAW,ROOT
from research.r12_reserve import groups
from research.r12_benchmark import write

def main():
    read=lambda name:pd.read_csv(OUT/f'{name}.csv')
    old=read('exposure')
    timing=read('timing')
    status=read('quarantine').groupby('launch').size().to_frame('catalogue')
    status=status.join(timing.groupby('launch')[['prefix','d30','d90','d180']].sum()).fillna(0).astype(int)
    status['prior_studies']=old.groupby('launch').study.nunique().reindex(status.index,fill_value=0)
    status['flag']=np.select([status.prior_studies.gt(0),status.index=='2026-051',status[['d30','d90','d180']].max(axis=1).ge(30)],
        ['prior_manifest','pending_OMM','needs_manual_review'],'small_or_unavailable')
    assert set(groups()['2026-051']).isdisjoint(old.id.astype(str))
    write(status.reset_index(),'eligibility')
    metrics=[]
    oldcycles=pd.read_csv(ROOT/'cloud-phase-v1/cycles.csv')
    for panel in ('original','sync'):
        b=read('motion2_'+panel)
        assert b.duplicated(['id','h']).sum()==0
        if panel=='original':
            hit=b.dropna(subset=['turn']).merge(oldcycles,on=['id','h'],validate='one_to_one')
            np.testing.assert_allclose(hit.turn,hit.phase/(2*np.pi),atol=1e-8)
        good=b.dropna(subset=['base_turn_error','weather_turn_error'])
        same=good.groupby('id').size()
        for cohort,g in [('common',good),('strict',good[good.strict==True]),('longitudinal',good[good.id.isin(same[same==3].index)])]:
            for h,d in g.groupby('h'):
                rows=b[b.h==h]
                lost=rows[rows.decay=='before']
                stats=dict(panel=panel,cohort=cohort,h=h,n=len(d),slow=int((d.base_n_deg_day<0).sum()),
                    bias=d.base_turn_error.median(),proxy_n=d.initial_rate_proxy.count(),
                    phase_proxy=d.initial_phase_proxy.abs().median(),rate_proxy=(d.initial_rate_proxy*d.epoch_days).abs().median(),
                    prefix_check=(d.prefix_bias*d.epoch_days).abs().median(),linear=(d.linear_turn-d.turn).abs().median(),
                    matched=len(rows.dropna(subset=['matched'])),before=len(lost),base_exit_before=lost.base_exit.sum(),
                    weather_exit_before=lost.weather_exit.sum())
                for m in ('base','weather'):
                    for k in ('turn_error','n_deg_day','aligned','radius_km','normal_km'):
                        stats[m+'_'+k]=d[m+'_'+k].abs().median()
                    stats[m+'_position_all']=rows[m+'_km'].median()
                metrics.append(stats)
    write(metrics,'motion_summary')
    obs=read('objects')
    assert not obs.duplicated(['panel','id','h']).any()
    assert (read('availability').groupby(['panel','h']).n.sum()==5896).all()
    assert len(read('forces'))==12
    assert sum(len(pd.read_csv(p)) for p in OUT.glob('solver_*.csv'))==108
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    paths=[*OUT.glob('*.csv'),OUT/'events.html',RAW/'satcat.csv',*ROOT.parent.joinpath('research').glob('r12_*.py')]
    with (OUT/'checksums.json').open('x') as f:json.dump({str(p):digest(p) for p in paths},f,indent=2)
if __name__=='__main__':main()

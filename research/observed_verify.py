"""Independent support checks, matched geometry and plot data for the development run."""
import json
import numpy as np
import pandas as pd
from research.observed_members import OUT,H,FAMILIES,counts,summary,read,RADII,take
from research.exposure_score import MAIN
from research.observed_breakup import OUT as BREAK,PARENTS
from research.observed_inputs import ROOT,DAY
from research.observed_cloud import OUT as CLOUD

def verify():
    coverage=pd.read_csv(CLOUD/'coverage.csv')
    assert coverage.issued.sum()==9936 and coverage.tight.sum()==4943
    tables=pd.read_csv(OUT/'coverage.csv')
    sample=json.loads((ROOT/'sample.json').read_text())
    rows=[]
    for h in H:
        for g in FAMILIES:
            name=f'{g}_{h}'
            b=read(OUT/name,'all')
            models={m:read(MAIN/name,m) for m in ('sgp4','shared','regression')}
            common=sorted(set.intersection(*(set(a['ids']) for a in models.values())))
            assert len(common)>0
            off=np.array([abs((sample[k]['pairs'][str(120+h)][0]-sample[k]['start'])/DAY-120-h) for k in b['ids']])
            assert max(off)<=3
            with np.load(OUT/name/'forecast.npz') as f:
                add=counts(f['mixed'][:,f['status']=='extra'])
            for width in (.25,1.,3.):
                y=counts(b['fixed'][:,off<=width])
                for model,a in models.items():
                    x=counts(a['mixed'][:,take(a,common)])
                    for method,p in [('issued',x),('extended',x+add)]:
                        for j,r in enumerate(RADII):
                            rows.append(dict(model=model,family=g,h=h,width=width,method=method,n=len(common),
                                             radius=r,**summary(p[:,j],y[:,j])))
    scores=pd.DataFrame(rows)
    scores.to_csv(OUT/'matched.csv',index=False,mode='x')
    print(scores.query('radius==150').groupby(['width','model','method']).mae.mean().unstack())
    print(scores.query('radius==150 and width==3 and method=="extended"').groupby(['family','model']).mae.mean().unstack())
    print(tables.reference.sum(),tables[tables.kind=='late'].occupancy.sum()/tables.occupancy.sum())
    for path in (OUT/'hybrid-v2.csv',CLOUD/'forecasts.csv',BREAK/'metrics.csv',BREAK/'controls.csv',BREAK/'observations.csv'):
        df=pd.read_csv(path)
        assert np.isfinite(df.select_dtypes('number')).all().all(),path
    metrics=pd.read_csv(BREAK/'metrics.csv')
    assert len(metrics)==4*2*(3*8+3*2)
    early=metrics[metrics.panel=='early'].pivot(index=['run','cloud'],columns='model',values='joint_km')
    assert (early.transfer<early.prior).all()
    print('Verified all 24 early contrasts')

def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    a=pd.read_csv(BREAK/'observations.csv')
    sim=pd.read_csv(BREAK/'gabbard.csv')
    fig,axes=plt.subplots(4,3,figsize=(11,10),sharex=True,sharey=True,layout='constrained')
    for i,g in enumerate(PARENTS):
        d=a[(a.cloud==g)&(a.label=='first')&(a.age<=30)]
        axes[i,0].set_ylabel(g+'\nAltitude (km)')
        for j,k in enumerate(('Early GP','prior','transfer')):
            f=d if j==0 else sim[(sim.cloud==g)&(sim.model==k)].sample(n=len(d),random_state=41)
            ax=axes[i,j]
            for col,c in [('apogee','#146499'),('perigee','#c75b1a')]:
                ax.scatter(f.period,f[col],s=3,c=c,alpha=.5,label=col)
            if not i:ax.set_title(k)
            if i==3:ax.set_xlabel('Period (min)')
            ax.set_xlim(85,130)
            ax.set_ylim(0,3500)
            ax.grid(alpha=.15)
    axes[0,0].legend()
    fig.suptitle('Development clouds  |  First 30 days and equal-size release samples  |  Display limits clip tails')
    fig.savefig(BREAK/'gabbard.png',dpi=155)
    plt.close(fig)
if __name__=='__main__':
    verify()
    plot()


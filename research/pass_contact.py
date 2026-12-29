"""Replay updated GP alerts and inject measured relative residuals into central crossings."""
from research.pass_short import BASE,OUT,DATA,H,np,json,Path
from research.pass_score import at,lookup,pd
from research.pass_refresh import refreshed_screen


def crossing(error,velocity,half):
    """Straight central crossing with a fixed position offset over [-half,half]."""
    v2=velocity@velocity
    if not np.isfinite(v2) or v2<=0 or half<=0 or not np.isfinite(error).all():
        raise ValueError('Invalid crossing')
    dt=np.clip(-(error@velocity)/v2,-half,half)
    return np.linalg.norm(error+dt*velocity),dt


def run(out):
    out.mkdir(exist_ok=False)
    checks=[]
    cases=[]
    for h in H:
        data=json.loads((DATA/f'{h}.json').read_text())
        for family in ['both2009','fengyun','cosmos1408']:
            name=f'{family}_{h}'
            with np.load(BASE/(name+'.npz')) as archive:
                ids=archive['ids'].tolist()
                target=archive['target']
                t=archive['t']
            index={r['prefix']['id']:r for r in data if r['confirmed']}
            center=index[ids[0]]['center']
            records={k:[(index[k]['prefix']['history'][-1],None),(index[k]['latest'],None)] for k in ids}
            replay=refreshed_screen(records,center-43200,center+t-1800,25.,epoch_proxy=True)
            assert replay['ids']==ids
            expected=lookup(json.loads((OUT/(name+'.json')).read_text())['latest'],25)
            actual=lookup(replay['alerts'],25)
            assert actual.keys()==expected.keys()
            age=np.array([replay['ledger'][k]['age_at_start_s'] for k in ids])/3600+.5
            checks.append(dict(family=family,h=h,n=len(ids),alerts=len(actual),age50=np.median(age),
                               age90=np.quantile(age,.9),older24=sum(age>24)))
            ref=lookup(json.loads((BASE/(name+'.json')).read_text())['target'],25)
            for (i,j),a in ref.items():
                x=at(target,i,j,a['t'],60)
                y=at(replay['states'],i,j,a['t'],60)
                delta=y[:3]-x[:3]
                miss,dt=crossing(delta,x[3:],30.)
                cases.append(dict(family=family,h=h,i=ids[i],j=ids[j],km=a['km'],speed=a['speed'],
                    central=30<=a['t']<=3570,age=max(age[i],age[j]),hit=(i,j) in actual,
                    error=np.linalg.norm(delta),injected_miss_m=1000*miss,offset_s=dt))
    pd.DataFrame(checks).to_csv(out/'coverage.csv',index=False)
    d=pd.DataFrame(cases)
    d.to_csv(out/'crossings.csv',index=False)
    g=d[d.central & (d.speed>=1)]
    print('fast interior',len(g),g.injected_miss_m.describe(),sum(g.injected_miss_m<=1),
          sum(g.injected_miss_m<=10),sum(abs(g.offset_s)==30))
    print(d.groupby(['family',d.age>24]).hit.agg(['size','sum','mean']))


if __name__=='__main__':
    run(Path('results/pass-contact-v1'))

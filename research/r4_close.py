"""Post-hoc scale transfer and retrospective forcing checks on development data."""
import numpy as np
import pandas as pd
import json
from research.r4_cloud import OUT,BASE,ROOT,cache,write
from research.cloud_density import Atmosphere

def transfer(a,r):
    past=a[(a.id!=r.id)&(a.day<=r.day-1)&(a.day>=r.day-30)]
    z=past.sort_values('day').drop_duplicates('id',keep='last')
    return np.exp(np.log(z.learned/z.area).mean()),len(z)

def main():
    a=pd.read_csv(OUT/'anchors.csv')
    obs=pd.read_csv('results/cloud-cal-v1/daily.csv').query("source=='CHAMP'")
    rows=[]
    for r in a.itertuples():
        scale,n=transfer(a,r)
        logs=obs.loc[(obs.day>=np.floor(r.day)-14)&(obs.day<np.floor(r.day)-1),'log_ratio']
        rows.append(dict(id=r.id,day=r.day,n=n,raw=r.learned/r.area,direct=r.direct/r.area,
            corrected=r.learned/r.area/scale,champ=r.learned/r.area/np.exp(logs.median()) if len(logs)>=3 else np.nan))
    write('transfer',rows)
    c=cache()
    env=Atmosphere()
    rows=[]
    for k,panel in enumerate(('original','sync')):
        data=json.loads((BASE/(panel+'.json')).read_text())
        j=env.index(data)[0].numpy()
        idx=c.loc[c.sync==k]
        future=env.log[j[:,None]+np.arange(1,181),14].exp().mean(1)
        projected=c.dynamic.log.reshape(-1,185,41)[:,1:181,14].exp().mean(1)[idx]
        flat=c.old.log[idx,14].exp()
        for r,p,f in zip(data,projected/future,flat/future):
            rows.append(dict(id=r['id'],cloud=r['cloud'],panel=panel,projected=float(p),flat=float(f)))
    write('forcing',rows)
    p=pd.concat([pd.read_csv(t) for t in OUT.glob('peer_*.csv')])
    old=pd.read_csv(ROOT/'objects.csv').query("panel=='sync'")
    keys=['id','cloud','h']
    assert len(p)==10*len(old) and not p.duplicated(keys+['context']).any()
    q=old.merge(p[p.context=='50'],on=keys,validate='1:1')
    assert len(q)==len(old)
    print('max peer difference',abs(q.km-q.peer).max())
    np.testing.assert_allclose(q.km,q.peer,atol=.001)
    print(p.groupby(['context','h']).km.median().unstack().round(1))
    print(pd.DataFrame(rows).groupby(['panel','cloud'])[['flat','projected']].median())
if __name__=='__main__':main()

"""Published compact satellite references plus ILRS ANDE nominal diameter/measured masses."""
import csv,json
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from research.cloud_atmosphere import profiles
from research.cloud_joint import prepare_joint
from research.cloud_density import Atmosphere,R
from research.r4_recovery import OUT,restore,infer

def windows():
    source=json.loads(Path('results/prop-v1/spheres.json').read_text())
    with open('results/g-anchor-v1/2025/elements.csv') as f:
        for r in csv.DictReader(f):
            source.setdefault(r['id'],[]).append([r['line1'],r['line2']])
    ref={'12388':.00531,'14483':.00537,'23278':.00531}
    for i,w in [('35693',60.5),('35694',104.61)]:
        ref[i]=np.pi*(19*.0254/2)**2/(w*.45359237)
    rows=[]
    for key,area in ref.items():
        track={}
        for a,b in source[key]:
            assert int(a[2:7])==int(b[2:7])==int(key)
            epoch=int(np.datetime64('20'+a[18:20]+'-01-01').astype(int))+float(a[20:32])-1
            track[epoch]=[a,b]
        days=np.array(sorted(track))
        for start in np.arange(np.floor(days.min()),days.max(),14):
            d=days[(days>=start)&(days<start+14)]
            if len(d)<3 or np.ptp(d)<7:continue
            rows.append(dict(id=key,area=area,history=[track[t] for t in d],times=(d*86400).tolist()))
    return rows

class History:
    def index(self,rows):
        t=np.array([r['times'][-1]/86400 for r in rows])
        j=np.searchsorted(self.days,np.floor(t))
        assert np.all(self.days[j]==np.floor(t))
        return torch.from_numpy(j),torch.from_numpy(t%1)

@torch.no_grad()
def run():
    torch.set_num_threads(1)
    rows=windows()
    env=History()
    env.days=np.unique([int(r['times'][-1]//86400)-i for r in rows for i in range(16)])
    log,drv=profiles(env.days)
    env.log,env.drv=torch.from_numpy(log),torch.from_numpy(drv)
    env.cos=Atmosphere().cos
    s,ix,x=prepare_joint(rows,env)
    direct,learned=infer(s,ix,x,env,restore('cosmos1408','decay'))
    q=pd.DataFrame([dict(id=r['id'],day=r['times'][-1]/86400,n=len(r['history']),area=r['area']) for r in rows])
    q['perigee']=R*(s[:,6]*(1-s[:,2])-1).numpy()
    q['apogee']=R*(s[:,6]*(1+s[:,2])-1).numpy()
    q['direct'],q['learned']=direct,learned
    q.to_csv(OUT/'anchors.csv',mode='x',index=False)
if __name__=='__main__':run()

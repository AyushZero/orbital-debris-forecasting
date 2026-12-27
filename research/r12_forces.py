"""Fixed-area force audit. Compare catalogue discrepancies, not raw vectors across frames."""
import pandas as pd
import numpy as np
import torch,json
from debris.run import context,Hybrid,CLEAN
from debris.fast_forecast import propagate
from research.r12_inventory import OUT,csvout

@torch.no_grad()
def main():
    df=pd.read_csv(OUT/'objects.csv',dtype={'id':str})
    df=df[(df.panel=='original')&(df.h==30)]
    weather={int(k):v for k,v in json.loads((CLEAN/'weather.json').read_text()).items()}
    net=Hybrid('fixed')
    rows=[]
    for cloud,g in df.groupby('cloud'):
        g=g.sort_values(['perigee','id'])
        for q in (.1,.5,.9):
            r=g.iloc[int(len(g)*q)]
            track=np.load(CLEAN/f'{r.id}.npy')
            a,b=track[np.searchsorted(track[:,0],[r.origin,r.target])]
            assert abs(a[0]-r.origin)<1e-4 and abs(b[0]-r.target)<1e-4
            d=b[0]-a[0]
            env=context(weather,a,d,'persistence')
            out=dict(id=r.id,cloud=cloud,quantile=q,perigee=r.perigee,fixed=r.fixed,sgp4=r.sgp4,calibrated=r.calibrated)
            for step in (60,30):
                try:
                    p=next(propagate(net,torch.tensor(a[1:7]),env,.02,[d],step))[:3].numpy()
                    out[f'rk{step}']=np.linalg.norm(p-b[1:4])/1000
                    if step==60: previous=p
                    else: out['step_delta']=np.linalg.norm(previous-p)/1000 if out['rk60']!=20000 else None
                except ArithmeticError:
                    out[f'rk{step}']=20000
                    out['step_delta']=None
            rows.append(out)
            print(out,flush=True)
    csvout('forces.csv',rows)
if __name__=='__main__': main()

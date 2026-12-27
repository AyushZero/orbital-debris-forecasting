"""Post hoc fixed-weight sensitivity for Cosmos-1408. Not candidate predictors."""
from copy import copy
import numpy as np
import torch
import pandas as pd
from research.r3_score import ROOT,restore,cache,rollout
from research.r3_audit import write

@torch.no_grad()
def run():
    c=cache()
    nets=restore('cosmos1408','decay')
    out=[]
    for panel in ['original','sync']:
        k=np.where((c.family=='cosmos1408')&(c.sync==(panel=='sync')))[0]
        b=pd.read_csv(ROOT.parent/f'r12-v1/motion2_{panel}.csv',dtype={'id':str})
        b=b[b.h==180].set_index('id').loc[c.ids[k]]
        orig=180+c.delta[k]
        d=b.epoch_days.values
        ix=np.flatnonzero(np.isfinite(b.base_turn_error.values))
        j=np.r_[k,k[ix]]
        t=c.s.new_tensor(np.r_[orig,d[ix]])
        for label in ['replay','flat27','no_trend','old_prefix']:
            alt=copy(c)
            if label=='old_prefix':alt.new=c.x
            if label=='flat27':
                alt.dynamic=copy(c.dynamic)
                alt.dynamic.log=c.old.log.repeat_interleave(185,0)
            if label=='no_trend':
                alt.dynamic=copy(c.dynamic)
                diff=c.dynamic.log[::185]-c.old.log
                days=torch.arange(185,dtype=c.s.dtype)[None,:,None]
                alt.dynamic.log=(c.old.log[:,None]+diff[:,None]*(-days/7).exp()).flatten(0,1)
            z,ok,_=rollout(alt,nets,'decay',j,t,c.test_peer,363)
            live=ok[:len(k)].numpy()
            a=z[len(k):].numpy()
            valid=ok[len(k):].numpy()
            turns=(a[:,3]+a[:,4])/(2*np.pi)-b.turn.values[ix]
            rate=(a[:,5]-b.target_n.values[ix])*1440*360/(2*np.pi)
            status=c.status[k,2]
            out.append(dict(panel=panel,probe=label,n=len(ix),valid=valid.sum(),turns=np.median(abs(turns[valid])),
                rate_bias=np.median(rate[valid]),abs_rate=np.median(abs(rate[valid])),
                early_exit=((~live)&(status==1)).sum(),false_exit=((~live)&(status==0)).sum()))
    write(out,'probe')
if __name__=='__main__':run()

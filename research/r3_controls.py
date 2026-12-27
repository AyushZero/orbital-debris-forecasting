"""Auxiliary direct average-rate controls on the same histories and scored epochs."""
import numpy as np
import torch
from torch import nn
from sklearn.ensemble import HistGradientBoostingRegressor
from research.r3_train import cache,H,FOLDS,ROOT
from research.cloud_memory import evolve

class Sequence(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj=nn.Linear(4,16)
        self.enc=nn.TransformerEncoderLayer(16,2,32,dropout=0,batch_first=True)
        self.head=nn.Linear(24,1)
        self.double()
    def forward(self,seq,mask,context):
        y=self.enc(self.proj(seq),src_key_padding_mask=~mask)
        avg=y.masked_fill(~mask[:,:,None],0).sum(1)/mask.sum(1).clamp_min(1)[:,None]
        return self.head(torch.cat([avg,context],1)).flatten()

def run():
    c=cache()
    tokens,mask,ctx,raw,prior,recent=c.new
    # All tokens for least squares. Last 24 time-tagged observations for sequence.
    dt=tokens[:,:,0]*14
    drift=torch.sinh(tokens[:,:,1]*5)/1e5
    ls=((dt*drift*mask).sum(1)/(3*(mask*dt.square()).sum(1)).clamp_min(1e-10)).clamp_min(0)
    ind=torch.topk(-dt.masked_fill(~mask,1e6),min(24,mask.shape[1]),dim=1).indices
    seq=tokens.gather(1,ind[:,:,None].expand(-1,-1,4))
    good=mask.gather(1,ind)
    assert good.any(1).all()
    anchor=recent.clamp_min(1e-10)
    for fold in FOLDS:
        path=ROOT/f'{fold}_aux.npz'
        if path.exists():continue
        torch.manual_seed(7)
        records=[]
        for k,d,y,a,h in c.train[fold]:
            if h not in H:continue
            keep=(~c.val[k])&(a[:,0,4]>0)
            records.append((k[keep],d[keep],a[keep,0,1]))
        k,d,n=[np.concatenate(col) for col in zip(*records)]
        assert not (c.family[k]==fold).any()
        rate=((torch.from_numpy(n)/c.s[k,5]-1)/(3*torch.from_numpy(d))).clamp_min(1e-10)
        target=(rate/anchor[k]).log().clamp(-3,3)
        def features(ix,days):
            return torch.cat([ctx[ix],(anchor[ix,None].log()+13)/5,days[:,None]/180],1)
        def tree(ix,days):
            return torch.cat([features(ix,days),torch.asinh(1e6*torch.stack([ls[ix],prior[ix]],1))],1).numpy()
        days=torch.from_numpy(d)
        boost=HistGradientBoostingRegressor(loss='absolute_error',max_iter=80,max_leaf_nodes=15,
                                           early_stopping=False,random_state=7).fit(tree(k,days),target.numpy())
        net=Sequence()
        opt=torch.optim.AdamW(net.parameters(),lr=.005)
        for _ in range(160):
            idx=torch.randint(len(k),(96,))
            ii=k[idx]
            pred=net(seq[ii],good[ii],features(ii,days[idx]))
            loss=nn.functional.smooth_l1_loss(pred,target[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
        out={}
        net.eval()
        with torch.no_grad():
            for h in H:
                # The comparison epochs are shared by all controls.
                from research.cloud_panel import OUT
                ix=np.flatnonzero(c.family==fold)
                time=np.full(len(ix),float(h))+c.delta[ix]
                import pandas as pd
                meta=pd.read_csv(ROOT.parent/'r12-v1'/'objects.csv',dtype={'id':str})
                lookup=meta[meta.h==h].set_index(['panel','id']).actual_days.to_dict()
                for j,i in enumerate(ix):time[j]=lookup.get(('sync' if c.sync[i] else 'original',c.ids[i]),time[j])
                t=torch.from_numpy(time)
                rates=dict(least_squares=ls[ix],boost=anchor[ix]*torch.from_numpy(boost.predict(tree(ix,t))).exp(),
                    transformer=anchor[ix]*net(seq[ix],good[ix],features(ix,t)).clamp(-3,3).exp())
                for name,b in rates.items():
                    p,v,ok=evolve(c.s[ix],t,torch.stack([b,b,torch.ones_like(b)],1))
                    out[f'{name}_{h}']=np.column_stack((p,v,ok))
        np.savez(path,ix=ix,**out)
        print(fold,len(k),flush=True)
if __name__=='__main__':run()

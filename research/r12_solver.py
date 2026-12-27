"""Short convergence probes on the unchanged development joint model. No model export."""
from unittest.mock import patch
import hashlib,time
import numpy as np
import torch
import research.cloud_joint_train as jt
from research.r12_inventory import OUT,csvout

def main():
    torch.set_num_threads(1)
    rows,blocks,s,index,x,env=jt.dataset()
    hold=np.array([int(hashlib.sha256(('r2-'+r['id']).encode()).hexdigest(),16)%5==0 for r in rows])
    train=[]
    validation=[]
    for fold,k,d,y in blocks:
        if fold=="cosmos1408":continue
        mask=hold[k]
        train.append((fold,k[~mask],d[~mask],y[~mask]))
        validation.append((k[mask],d[mask],y[mask]))
    assert not {rows[i]['id'] for _,k,*_ in train for i in k}.intersection(rows[i]['id'] for k,*_ in validation for i in k)
    integrate=jt.integrate
    Adam=torch.optim.AdamW
    Joint=jt.Joint
    for seed in (0,1):
        for steps in (12,48):
            name=f"solver_{seed}_{steps}.csv"
            if (OUT/name).exists():continue
            netlist=[]
            log=[]
            def create():
                netlist.append(Joint())
                return netlist[-1]
            def solve(*args,**kw):
                kw['steps']=steps
                return integrate(*args,**kw)
            class Monitor(Adam):
                updates=0
                def step(self,*a,**kw):
                    result=super().step(*a,**kw)
                    self.updates+=1
                    if self.updates in (12,24,48):
                        check(netlist[0],self.updates)
                    return result
            @torch.no_grad()
            def check(net,u):
                for h,budget in [(30,61),(90,181),(180,362)]:
                    take=[(k,d,y) for k,d,y in validation if abs(d.mean()-h)<2]
                    k,d,y=[np.concatenate(w) for w in zip(*take)]
                    area,tau,start=net(*(v[k] for v in x))
                    for res in (12,48,budget):
                        z,valid=integrate(s[k],s.new_tensor(d),env,tuple(v[k] for v in index),net.density,
                             steps=res,area=area,tau=tau,initial_drag=start)
                        p,v,ok=jt.decode(z)
                        err=np.where(ok&valid,(p-s.new_tensor(y[:,:3])).norm(dim=1).numpy(),20000.)
                        if res==12: coarse=p
                        log.append(dict(seed=seed,steps=steps,updates=u,h=h,score_steps=res,n=len(k),
                           failures=int((~(ok&valid)).sum()),median=np.median(err),p90=np.percentile(err,90),
                           mean=err.mean(),log=np.log1p(err).mean(),shift12=float((p-coarse).norm(dim=1).median()),
                           shift90=float((p-coarse).norm(dim=1).quantile(.9))))
            with patch.object(jt,'Joint',create),patch.object(jt,'integrate',solve),patch.object(torch.optim,'AdamW',Monitor):
                jt.train(seed,train,s,index,x,env,model=create)
            assert len(log)==27
            csvout(name,log)
            print(name,log[-1],flush=True)
if __name__=='__main__':main()

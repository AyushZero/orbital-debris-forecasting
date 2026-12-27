"""Retrospective attribution only. Later atmosphere and future rates are oracles."""
import csv,json
import numpy as np
import pandas as pd
import torch
from research.cloud_cal_score import BASE,Atmosphere,Climate,load,prepare_joint,gate,calibration,integrate,decode,R,step_counts
from research.cloud_phase_cycles import unwrap,coefficients,initial,TAU,DAY,utc,RAW
from research.r12_inventory import OUT,RAW as SAT
from research.cloud_benchmark import errors

def arcs(rows):
    hist={r["id"]:{r["times"][-1]:r["history"][-1]} for r in rows}
    for year in (2021,2022):
        with (RAW/f"gp-annual-{year}.csv").open(encoding="utf-8-sig") as f:
            for rec in csv.DictReader(f):
                i=rec["NORAD_CAT_ID"]
                if i not in hist or rec["OBJECT_TYPE"]!="DEBRIS": continue
                a=hist[i]
                t=utc(rec['EPOCH'])
                start=next(iter(a))
                l,b=rec["TLE_LINE1"],rec["TLE_LINE2"]
                if start<t<start+182*DAY and l[9:14]==a[start][0][9:14] and float(b[52:63])>6.5:
                    a.setdefault(t,[l,b])
    return hist

def motion(pairs):
    z=initial(pairs)
    md,wd,*_=coefficients(z)
    return (z[:,3]+z[:,4]).numpy(),(md+wd).numpy()*1440/TAU,z[:,5].numpy()

def labels(rows):
    history=arcs(rows)
    out={}
    for r in rows:
        i=r["id"]
        times=r['times']
        keep=[j for j,(l,b) in enumerate(r['history']) if l[9:14]==r['history'][-1][0][9:14] and float(b[52:63])>6.5]
        phase,rate,n=motion([r['history'][j] for j in keep])
        t=(np.array(times)[keep]-times[-1])/DAY
        y,ok=unwrap(t*DAY,phase,rate)
        # Prefix consistency diagnostic from integrated phase vs catalogued endpoint rates
        lag=(y[-1]-y[0])/TAU-(rate[-1]+rate[0])*.5*(-t[0])
        bias=lag/(-t[0]) if ok[-1] and -t[0]>=7 else np.nan
        # Estimate initial uncertainty scales by extrapolating from earlier records.
        use=(t<0)&(t>=-7)
        dr=dp=np.nan
        if ok[-1] and use.sum()>=3 and np.ptp(t[use])>=2 and t[-2]>=-2:
            slope,intercept=np.polyfit(t[use],rate[use],1)
            dr=intercept-rate[-1]
            dp=(y[-2]-y[-1])/TAU-intercept*t[-2]-.5*slope*t[-2]**2
        a=history[i]
        for h in ('30','90','180'):
            if h in r['targets']:
                epoch,pair=r['targets'][h]
                a[epoch]=pair
        t=np.array(sorted(a))
        phase,rate,n=motion([a[k] for k in t])
        y,ok=unwrap(t,phase,rate)
        _,strict=unwrap(t,phase,rate,3,.05)
        for h in ('30','90','180'):
            if h not in r['targets']:continue
            j=t.searchsorted(r['targets'][h][0])
            d=(t[j]-t[0])/DAY
            good=ok[j] and all(p[0][9:14]==r["history"][-1][0][9:14] for _,p in r["targets"].values())
            out[i,h]=dict(turn=y[j]/TAU if good else np.nan,strict=bool(strict[j] and good),epoch_days=d,
                initial_phase_proxy=dp,initial_rate_proxy=dr,
                initial_rate=rate[0],terminal_rate=rate[j],target_n=n[j],prefix_bias=bias,
                linear_turn=phase[0]/TAU+d*(rate[0]+rate[j])*.5)
    return out

@torch.no_grad()
def run(panel):
    torch.set_num_threads(1)
    rows=[r for r in json.loads((BASE/f'{panel}.json').read_text()) if r['cloud']=='cosmos1408']
    ids=[r['id'] for r in rows]
    env=Atmosphere()
    s,(j,f),x=prepare_joint(rows,env)
    climate=Climate(env)
    nets,point=load('cosmos1408',ids)
    weight=gate(s,x,climate,j)
    hp=R*(s[:,6]*(1-s[:,2])-1)
    def params(net):
        area,tau,start=net(*x)
        return torch.stack([area.log(),tau.log(),start,net.density(hp,climate.drv[j])])
    a,t,st,b=torch.stack([torch.lerp(params(m),params(n),weight) for m,n in zip(nets,point)]).mean(0)
    recent,long,*_=calibration(env.days[j.numpy()])
    density_area=(a+b+long-recent).exp()
    cat=pd.read_csv(SAT/'satcat.csv',dtype=str,encoding='utf-8-sig').set_index('NORAD_CAT_ID')
    decay=pd.to_datetime(cat.loc[ids,'DECAY']).values.astype('datetime64[D]')
    lab=labels(rows)
    archived=pd.read_csv(OUT/'objects.csv',dtype={'id':str})
    outputs=[]
    for h in (30,90,180):
        times=np.array([r['times'][-1] for r in rows])
        end=np.array([r['issue'] for r in rows])+h*DAY
        day=end.astype('datetime64[s]').astype('datetime64[D]')
        k=np.array([i for i,r in enumerate(rows) if str(h) in r['targets']])
        targets=pd.DataFrame([lab[ids[i],str(h)] for i in k])
        data=pd.DataFrame(dict(id=ids,panel=panel,h=h,perigee=hp.numpy(),tau=t.exp().numpy(),
           decay=np.select([decay<day,decay==day,decay>day],['before','same','later'],'unknown')))
        data.loc[k,'matched']=1
        for name in targets:data.loc[k,name]=targets[name].values
        steps=step_counts(panel)[h]
        def forecast(ix,d,weather=False):
            return integrate(s[ix],s.new_tensor(d),env if weather else climate,(j[ix],f[ix]),None,
                area=density_area[ix],tau=t[ix].exp(),initial_drag=st[ix],steps=steps,observed=weather)
        sub=archived[(archived.panel==panel)&(archived.h==h)&(archived.cloud=='cosmos1408')]
        assert sub.id.tolist()==[ids[i] for i in k]
        with np.load(BASE/f'{panel}_{h}d.npz') as file:
            q=file['reference'][np.isin(file['ids'],sub.id)]
        for mode in ('base','weather'):
            weather=mode=='weather'
            z,live=forecast(np.arange(len(ids)),(end-times)/DAY,weather)
            data[mode+'_exit']=(~live).numpy()
            if panel=='sync': zm,valid=z[k],live[k]
            else: zm,valid=forecast(k,targets.epoch_days.values,weather)
            p,v,ok=decode(zm)
            e=errors(p.numpy(),v.numpy(),(valid&ok).numpy(),q[:,:3],q[:,3:])
            if not weather:np.testing.assert_allclose(e['km'],sub.calibrated,atol=1e-5)
            for name in ['km','phase_deg','normal_km','radius_km']:
                data.loc[k,mode+'_'+name]=e[name]
            radial=np.linalg.norm(p.numpy(),axis=1)
            normal=e['normal_km']
            data.loc[k,mode+'_aligned']=np.hypot(normal,np.sqrt(np.maximum(radial**2-normal**2,0))-np.linalg.norm(q[:,:3],axis=1))
            # For turns use exact GP epochs, including on the synchronized panel.
            if panel=='sync': zm,valid=forecast(k,targets.epoch_days.values,weather)
            turns=(zm[:,3]+zm[:,4]).numpy()/TAU
            data.loc[k,mode+'_turn_error']=np.where(valid.numpy(),turns-targets.turn,np.nan)
            data.loc[k,mode+'_n_deg_day']=np.where(valid.numpy(),(zm[:,5].numpy()-targets.target_n)*1440*360/TAU,np.nan)
        outputs.append(data)
    pd.concat(outputs).to_csv(OUT/f'motion2_{panel}.csv',index=False,mode='x')
if __name__=='__main__':
    for panel in ('original','sync'):
        if not (OUT/f'motion2_{panel}.csv').exists(): run(panel)

"""One per-origin lineage, common trajectory scores, missingness and geometry."""
import numpy as np
import pandas as pd
from research.r12_inventory import ROOT,OUT,RAW
from research.cloud_cal_audit import load,H,FOLDS,shape,errors,summary,BASE
from research.cloud_memory import event
from research.cloud_ident_train import VARIANTS

def write(rows,name):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),mode='x',index=False)

def main():
    cat=pd.read_csv(RAW/'satcat.csv',dtype=str,encoding='utf-8-sig').set_index('NORAD_CAT_ID')
    led=pd.read_csv(BASE/'ledger.csv',dtype={'id':str})
    led=led[led.h.isin(H)].copy()
    day=pd.to_datetime(led.issue+led.h*86400,unit='s').dt.floor('D')
    decay=pd.to_datetime(led.id.map(cat.DECAY))
    led['decay']=np.select([day.isna(),decay.isna(),decay<day,decay==day],
        ['no_issue','unknown','before','same_day'],'later')
    led['edge']=led.cut.fillna(-1)
    write(led.groupby(['panel','cloud','h','status','decay','edge']).size().reset_index(name='n'),'availability')
    scores=[]; geo=[]; table=[]
    for panel in ('original','sync'):
        source=pd.read_csv(BASE/f'{panel}_scores.csv',dtype={'id':str})
        for h in H:
            ids,q,states,_,_=load(panel,h)
            meta=source[source.h==h].reset_index(drop=True)
            assert np.array_equal(meta.id,ids) and len(set(ids))==len(ids)
            labels=meta.cloud.values
            folds=np.array([event(c) for c in labels])
            path=f'{panel}_{h}d.npz'
            for folder,names in [('bridge',['analytic','trend','transfer','msis']),('memory',['static','shared']),
                                  ('joint',['direct','density','encoder','joint','no_density','weather_fix'])]:
                with np.load(ROOT/f'cloud-{folder}-v1'/path) as a:
                    assert np.array_equal(a['ids'],ids) and np.allclose(a['times'],meta.target,rtol=0,atol=1e-5)
                    for n in names: states[n]=a[n]
            for folder,modes in [('phase-v1',['peer','both']),('winding-v2',['winding','circular']),
                                 ('ident-v1',[v for v in VARIANTS if v!='individual']),('alt-v1',['profile'])]:
                for mode in modes:
                    arr=np.zeros((len(ids),7))
                    for fold in FOLDS:
                        key=f'{panel}_{fold}_'+('' if mode=='profile' else mode+'_')+str(h)
                        with np.load(ROOT/f'cloud-{folder}'/(key+'.npz')) as a:
                            ix=a['index']
                            assert np.array_equal(ix,np.where(folds==fold)[0])
                            arr[ix]=a['profile' if mode=='profile' else 'ensemble'][:,:7]
                    states[mode if mode!='anchored' else 'reference_density']=arr
            data={n:errors(a[:,:3],a[:,3:6],a[:,6].astype(bool),q[:,:3],q[:,3:6]) for n,a in states.items() if n!='refined'}
            stable=np.logical_and.reduce([~e['failed'] for e in data.values()])
            ref=data['sgp4']['km']
            np.testing.assert_allclose(ref,meta.sgp4)
            table.append(meta[['panel','h','id','cloud','origin','target','perigee','actual_days','label_offset_days']].assign(
                common=stable,**{n:e['km'] for n,e in data.items()}))
            for n,e in data.items():
                base=dict(panel=panel,h=h,model=n)
                for cloud in ['all',*np.unique(labels),'both2009']:
                    idx=(folds==cloud) if cloud=='both2009' else (labels==cloud if cloud!='all' else np.ones(len(ids),bool))
                    scores.append(dict(**base,cloud=cloud,**summary(e,ref,idx),extremes=int(((e['km']>10000)&~e['failed']&idx).sum())))
                    if panel=='sync' and cloud not in ('all','both2009'):
                        k=stable&idx
                        geo.append(dict(**base,cloud=cloud,n=k.sum(),**shape(states[n][k],q[k])))
    obj=pd.concat(table)
    check=pd.read_csv(ROOT/'cloud-cal-v1/objects.csv',dtype={'id':str})
    for n in check.columns[5:]:
        np.testing.assert_allclose(obj[n],check[n])
    write(obj,'objects')
    write(scores,'scores')
    write(geo,'geometry')
    data=pd.DataFrame(scores)
    for key,clouds in [('parent',['cosmos1408','iridium','cosmos2251','fengyun']),('event',['cosmos1408','both2009','fengyun'])]:
        write(data[data.cloud.isin(clouds)].groupby(['panel','h','model'])[['median','p90','capped_mean']].mean().reset_index(),key)
    print(len(scores),len(obj))
if __name__=='__main__':main()

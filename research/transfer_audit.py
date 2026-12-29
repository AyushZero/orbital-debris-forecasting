"""Post-score sensitivity to calendar alignment and out-of-support conditions."""
from research.transfer_check import *
from research.transfer_check import LIB


def audit(folder):
    frame=pd.read_csv(folder/'scores.csv')
    daily=pd.read_csv(folder/'daily.csv')
    with np.load(folder/'origins.npz') as data:
        starts=dict(zip(data['days'],data['starts']))
    if set(frame.source)=={'MSIS450'}:
        aligned=[]
        for issue,g in daily.groupby('issue'):
            day=int(np.datetime64(issue).astype(int))
            t=g.offset.to_numpy()
            drv=paths(day,starts[day],weather()[0])[:7]
            lon,lat=np.meshgrid(90*np.arange(4),-67.5+45*np.arange(4))
            coords=[np.repeat((day+t).astype('datetime64[D]').astype('datetime64[s]')[:,None],16,axis=1),
                    *[np.tile(a.ravel(),(len(t),1)) for a in (lon,lat)],np.full((len(t),16),450.)]
            rho=simulate(drv,*coords)
            ok=g.truth.notna().to_numpy()
            result=score(np.log(rho[:,ok].mean(1)),np.log(g.truth[ok].mean()))
            aligned.append(dict(source='MSIS450',h=180,issue=issue,model='aligned',
                            outside=frame.loc[frame.issue==issue,'outside'].iloc[0],**result))
        pd.DataFrame(aligned).to_csv(folder/'aligned.csv',mode='x',index=False)
        frame=pd.concat([frame,pd.DataFrame(aligned)],ignore_index=True)
    g=frame[frame.h==180]
    clean=~g.issue.isin(['2006-07-01','2011-01-01'])
    quiet=g.issue.str[:4].between('2018','2020')
    rows=[]
    for group,mask in [('complete_reference',clean),('inside',~g.outside),('outside',g.outside),
                       ('2018-20',quiet),('other',~quiet),('all',g.h==180)]:
        for (source,model),d in g[mask].groupby(['source','model']):
            rows.append(dict(source=source,model=model,group=group,n=len(d),crps=d.crps.mean(),
                             mae=d.mae.mean(),covered=d.covered.sum(),below=d.below.sum(),bias=d.error.mean()))
    table=pd.DataFrame(rows)
    table.to_csv(folder/'audit.csv',mode='x',index=False)
    print(table.query("model!='realized'").round(4).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('folder',type=Path)
    audit(cli.parse_args().folder)

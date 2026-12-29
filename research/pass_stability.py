"""Robustness of the GP refresh comparison to the catalogue reference choice."""
from research.pass_short import BASE,OUT,H,Path,json,np
from research.pass_score import lookup,pd


def run(out):
    out.mkdir(exist_ok=False)
    rows=[]
    for h in H:
        for family in ['both2009','cosmos1408','fengyun']:
            name=f'{family}_{h}'
            d=json.loads((BASE/(name+'.json')).read_text())
            recent=json.loads((OUT/(name+'.json')).read_text())
            with np.load(BASE/(name+'.npz')) as archive:
                available=np.isfinite(archive['later']).all((0,2))
            for radius in [5,25]:
                def pairs(records):
                    return {(i,j) for i,j in lookup(records,radius) if available[i] and available[j]}
                ref=pairs(d['target'])
                later=pairs(d['later'])
                for model in ('sgp4','shared','latest'):
                    standard=model if h==1 or model=='latest' else 'fresh_'+model
                    old=pairs(d[standard])
                    new=pairs(recent[model])
                    for key,truth in [('original',ref),('later',later),('intersection',ref&later),('union',ref|later)]:
                        rows.append(dict(family=family,h=h,radius=radius,model=model,reference=key,
                            n=len(truth),reviews24=len(old),reviews12=len(new),hit24=len(truth&old),hit12=len(truth&new),
                            gained=len((truth&new)-old),lost=len((truth&old)-new)))
    a=pd.DataFrame(rows)
    a.to_csv(out/'stability.csv',index=False)
    print(a.query("model=='sgp4'").groupby(['radius','reference'])[
        ['n','reviews24','reviews12','hit24','hit12','gained','lost']].sum().to_string())


if __name__=='__main__':
    run(Path('results/pass-stability-v1'))

"""Direct slow-pass verification and matched review workload."""
from research.pass_short import BASE,OUT,H,torch,np,json,Path
from research.pass_inputs import ROOT
from research.pass_replay import inputs,parameters,event,evolve,SimpleNamespace
from research.pass_score import lookup,metrics,pd
from research.pass_review import direct_pass,review

FINE=Path('results/pass-fine-v1')


@torch.no_grad()
def verify(family,h,coarse,fine):
    data=json.loads((ROOT/f'{h}.json').read_text())
    rows=[b['prefix'] for b in data if b['confirmed'] and event(b['prefix']['cloud'])==family]
    for model in ('shared','regression'):
        small=lookup(fine[model],50)
        for k,a in lookup(coarse[model],50).items():
            b=small[k]
            if abs(a['t']-b['t'])<=1:
                continue
            pair=[rows[i] for i in k]
            s=inputs(pair)[0]
            ctx=SimpleNamespace(s=s,ids=np.array([r['id'] for r in pair]),family=np.array([family]*2))
            z=parameters(pair,ctx)[model]
            offset=s.new_tensor([r['issue']+h*86400-1800-r['times'][-1] for r in pair])
            def pos(t):
                d=(offset+t)/86400
                p,v,ok=evolve(s,d,z)
                assert ok.all()
                return (p[0]-p[1]).numpy()
            fit=direct_pass(pos,a['t'],0,3600,120)
            other=direct_pass(pos,b['t'],0,3600,60)
            assert not fit['edge'] and not other['edge']
            grid=np.arange(-120,120.01,.1)
            d=((offset[None,:]+s.new_tensor(grid[:,None]+a['t']))/86400).reshape(-1)
            p,_,ok=evolve(s.repeat(len(grid),1),d,z.repeat(len(grid),1))
            assert ok.all()
            dense=(p[::2]-p[1::2]).norm(dim=1).numpy()
            yield dict(family=family,h=h,model=model,i=pair[0]['id'],j=pair[1]['id'],speed=b['speed'],
                coarse=a['t'],fine=b['t'],direct=fit['t'],repeat=other['t'],dense=a['t']+grid[dense.argmin()],
                km=fit['km'],delta_m=(a['km']-fit['km'])*1000)


def run(out):
    out.mkdir(exist_ok=False)
    torch.set_num_threads(1)
    checks=[]
    scores=[]
    for h in H:
        for family in ('both2009','cosmos1408','fengyun'):
            name=f'{family}_{h}.json'
            full=json.loads((BASE/name).read_text())
            if h in (1,30):
                checks.extend(verify(family,h,full,json.loads((FINE/name).read_text())))
            with np.load((BASE/name).with_suffix('.npz')) as archive:
                n=len(archive['ids'])
                for key in ['latest','fresh_sgp4','fresh_shared','fresh_regression']:
                    if h==1:
                        key=key.removeprefix('fresh_')
                    assert np.isfinite(archive[key]).all()
            for lead in [24,12]:
                if lead==24:
                    models={m:full[('fresh_' if h!=1 and m!='latest' else '')+m]
                            for m in ['sgp4','shared','latest','regression']}
                else:
                    models=json.loads((OUT/name).read_text())
                for radius in [5,25]:
                    target=lookup(full['target'],radius)
                    primary=models['sgp4']
                    dual=review(primary,models['shared'],radius)
                    union=[r.get('primary',r.get('secondary')) for r in dual]
                    budget=primary[:len(union)]
                    for model,alerts in {**models,'union':union,'budget':budget}.items():
                        found=lookup(alerts,50 if model=='budget' else radius)
                        scores.append(dict(h=h,family=family,lead=lead,radius=radius,model=model,
                            short=max(0,len(union)-len(budget)),**metrics(target,found,np.ones(n,bool))))
    df=pd.DataFrame(scores)
    df.to_csv(out/'reviews.csv',index=False)
    pd.DataFrame(checks).to_csv(out/'direct.csv',index=False)
    print(pd.DataFrame(checks).round(4).to_string(index=False))
    print(df.groupby(['lead','radius','model'])[['ref','alerts','hits','within60','short']].sum())


if __name__=='__main__':
    run(Path('results/pass-audit-v1'))

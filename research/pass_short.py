"""12 h clock sensitivity with the identical reference and pair universe."""
from research.pass_replay import H,Path,json,np,torch,event,sgp,learned,screen

DATA=Path('results/pass-input-12h-v1')
BASE=Path('results/pass-replay-v1')
OUT=Path('results/pass-12h-v1')


def run():
    OUT.mkdir(exist_ok=False)
    torch.set_num_threads(1)
    for h in H:
        data=json.loads((DATA/f'{h}.json').read_text())
        for center in sorted(set(r['center'] for r in data)):
            batch=[r for r in data if r['center']==center and r['confirmed']]
            name=event(batch[0]['prefix']['cloud'])+'_'+str(h)
            with np.load(BASE/(name+'.npz')) as archive:
                assert archive['ids'].tolist()==[b['prefix']['id'] for b in batch]
                t=archive['t']
            clock=center+t-1800
            rows=[r['update'] for r in batch]
            assert all(r['times'][-1]<=center-43200 for r in rows)
            models=dict(latest=sgp([b['latest'] for b in batch],clock),
                        sgp4=sgp([r['history'][-1] for r in rows],clock),**dict(learned(rows,clock)))
            results={}
            for m,y in models.items():
                if not np.isfinite(y).all():
                    raise ValueError((name,m,'Invalid states need ledger'))
                results[m]=screen(np.ascontiguousarray(y),t,50.)
            (OUT/(name+'.json')).write_text(json.dumps(results))
            print(name,flush=True)


if __name__=='__main__':
    run()

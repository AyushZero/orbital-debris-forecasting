"""P1/P2 replay in an empty directory or recheck a completed run.

Run from workspace root. Uses development inputs, frozen cross-fit weights, survival
sensitivities and older replay outputs for equality checks. No training or reserve reads.
"""
import argparse,json
from pathlib import Path
import pandas as pd
import numpy as np
from research import p1_replay as replay,p2_reference as ref,p1_score as score
from research import p2_verify as check,p2_sensitivity as sensitivity
from research.p2_verify import digest

def layout(root):
    return dict(ROOT=root/'p1-replay-v1',REF=root/'p2-reference-v1',FINE=root/'p2-fine-v1',
        OUT=root/'p1-score-v1',CHECK=root/'p2-check-v1',AUDIT=root/'p2-sensitivity-v1')

def rerun(root):
    root.mkdir(parents=True,exist_ok=False)
    paths=layout(root)
    # Bind only output locations in this single-process entry point.
    for module in (score,check,sensitivity):
        for name,path in paths.items():
            if hasattr(module,name):setattr(module,name,path)
    replay.run(paths['ROOT'])
    ref.run(paths['REF'])
    replay.run(paths['FINE'],True)
    score.run(paths['OUT'])
    check.run()
    sensitivity.run(paths['AUDIT'])

def leave_one(d):
    rows=[]
    for g in replay.FAMILIES:
        q=d[(d.family!=g)&(d.h>30)&(d.panel=='matched')&(d.radius==150)&(d.width==.25)]
        if len(q)!=40:raise ValueError('Incomplete event exclusion')
        x=q.groupby('name').mae.mean()
        for control in ['shared_fixed']+[k+'_mixed' for k in replay.MODELS[:-1]]:
            rows.append(dict(excluded=g,control=control,gain=1-x.shared_mixed/x[control]))
    return pd.DataFrame(rows)

def verify_index(index):
    items=json.loads(index.read_text())['files']
    if not items:raise ValueError('Empty manifest')
    for f,expected in items.items():
        if digest(Path(f))!=expected:raise ValueError('Changed file '+f)
    print('Verified',len(items),'hashes from',index)

def finish(root):
    p=layout(root)
    primary=p['CHECK']/'manifest.json'
    verify_index(primary)
    out=p['AUDIT']
    s=pd.read_csv(p['OUT']/'scores.csv')
    gates=pd.read_csv(p['OUT']/'gates.csv')
    if len(s)!=5130 or len(gates)!=9:raise ValueError(('Incomplete scores',len(s)))
    for row in gates.itertuples():
        actual=score.gate(s,row.candidate,row.control)
        assert actual['passed']==row.passed
        np.testing.assert_allclose(actual['gain'],row.gain,atol=1e-11)
    leave_one(s).to_csv(out/'leave_one.csv',index=False,mode='x')
    d=pd.read_csv(out/'sensitivity.csv')
    assert len(d)==1350
    assert np.array_equal(np.sort(np.concatenate([sensitivity.partition(k) for k in range(4)])),np.arange(192))
    v=d[d['shift']>=0].groupby(['panel','family','h','model','kind']).mae.mean()
    full=d[d['shift']==-1].set_index(['panel','family','h','model','kind']).mae.sort_index()
    np.testing.assert_allclose(v,full,atol=1e-12)
    q=s.query('h>30 and panel=="matched" and radius==150 and width==.25')
    q.groupby('name')[['mae','rmse','within']].mean().to_csv(out/'primary.csv',mode='x')
    sources=[primary,*out.glob('*.npz'),*out.glob('*.csv'),Path('research/p2_reproduce.py'),
        Path('research/p2_sensitivity.py'),Path('tests/test_p1_attribution.py')]
    sources.extend(sensitivity.PASS/f'{h}.json' for h in replay.H)
    index=out/'final.json'
    with index.open('x') as f:json.dump(dict(files={str(f):digest(f) for f in sources}),f,indent=2)
    verify_index(index)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    action=args.add_mutually_exclusive_group(required=True)
    action.add_argument('--replay',type=Path)
    action.add_argument('--finish',type=Path)
    action.add_argument('--verify',type=Path)
    a=args.parse_args()
    if a.verify:
        p=layout(a.verify)
        verify_index(p['AUDIT']/'final.json')
        verify_index(p['CHECK']/'manifest.json')
    else:
        if a.replay:rerun(a.replay)
        finish(a.replay or a.finish)


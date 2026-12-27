"""Check numerical sensitivity on matched sync cases and record provenance."""
import numpy as np
import json,hashlib
from pathlib import Path
import pandas as pd
import torch
from research.r3_score import ROOT,FOLDS,cache,restore,rollout,decode
from research.r3_audit import write

@torch.no_grad()
def run():
    c=cache()
    rows=[]; splits=[]
    obj=pd.read_csv(ROOT/'objects.csv',dtype={'id':str})
    for fold in FOLDS:
        held=c.family==fold
        tr=set(c.ids[~held&~c.val])
        va=set(c.ids[~held&c.val])
        te=set(c.ids[held])
        assert not (tr&va or tr&te or va&te)
        for role,mask in [('fit_pool',~held&~c.val),('validation_pool',~held&c.val),('excluded',held)]:
            splits.append(dict(fold=fold,role=role,ids=sorted(set(c.ids[mask])),
               early=int((c.status[mask]==1).sum()),later=int((c.status[mask]==0).sum())))
        for mode in ('decay','peer'):
            nets=restore(fold,mode)
            with np.load(ROOT/f'{fold}_{mode}_180.npz') as a:
                ix=a['ix']
                sel=c.sync[ix]&np.isin(c.ids[ix],obj.query("panel=='sync' and h==180").id)
                k=ix[sel]
                states=a['states'][sel]
                z,valid,_=rollout(c,nets,mode,k,c.s.new_tensor(a['d'][sel]),c.test_peer,726)
                p,v,ok=decode(z)
                live=(valid&ok).numpy()
                old=states[:,6].astype(bool)
                dist=np.linalg.norm(states[:,:3]-p.numpy(),axis=1)[old&live]
                rows.append(dict(fold=fold,model=mode,n=len(k),flips=int((live!=old).sum()),
                    median_km=np.median(dist),p99_km=np.quantile(dist,.99)))
    write(rows,'refinement')
    with (ROOT/'split.json').open('x') as f:json.dump(splits,f)
    assert len(list(ROOT.glob('*_*_?.json')))==90
    assert len(list(ROOT.glob('*.npz')))==75
    paths=[*ROOT.glob('*'),*Path('research').glob('r3_*.py'),Path('tests/test_r3.py')]
    with (ROOT/'checksums.json').open('x') as stream:
        json.dump({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()},stream,indent=2)
if __name__=='__main__':run()

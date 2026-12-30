"""Exact two-run check for a fresh P1/P2 reproduction, excluding archive metadata."""
import json,argparse,gzip,hashlib
from pathlib import Path
import numpy as np
from research.p2_reproduce import layout,verify_index,digest

def compare_file(first,second):
    if not second.is_file():raise FileNotFoundError(second)
    if first.suffix=='.npz':
        with np.load(first,allow_pickle=False) as a,np.load(second,allow_pickle=False) as b:
            if set(a.files)!=set(b.files):raise ValueError('Different array names')
            for key in a.files:
                np.testing.assert_array_equal(a[key],b[key],strict=True,err_msg=str(first))
    elif first.suffix=='.gz':
        with gzip.open(first) as a,gzip.open(second) as b:
            if a.read()!=b.read():raise ValueError('Different probe tables')
    elif digest(first)!=digest(second):
        raise ValueError('Different content '+str(first))

def run(primary,second):
    if primary.resolve()==second.resolve():raise ValueError('Supply separate runs')
    first,other=layout(primary),layout(second)
    for run in (first,other):
        verify_index(run['CHECK']/'manifest.json')
        verify_index(run['AUDIT']/'final.json')
    rows=[]
    for k in first:
        def files(root):
            # Conflicts is an additional raw-source forensic check in the first run only.
            return {f.relative_to(root) for f in root.rglob('*') if f.is_file()
                    and f.name not in {'manifest.json','final.json','conflicts.json'}}
        names=files(first[k])
        if names!=files(other[k]):raise ValueError('Different outputs in '+k)
        for name in sorted(names):
            compare_file(first[k]/name,other[k]/name)
        rows.append(dict(group=k,identical=len(names)))
    print(rows,flush=True)
    dest=second/'comparison.json'
    with dest.open('x') as f:json.dump(dict(primary=str(primary),second=str(second),checks=rows),f,indent=2)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('second',type=Path)
    args=parser.parse_args()
    run(Path('results'),args.second)

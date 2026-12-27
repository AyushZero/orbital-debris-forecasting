"""R6.1. Whole-ID exclusions only, all predictions and statistics delegated to locked R6."""
import argparse,csv,io,json
from pathlib import Path
from collections import defaultdict
from research import r6_lock as v1
from research.r6_lock import check,digest,dump,FAMILY,torch

BASE='cd775bd8c84145d8cc809d264854c0b402c19cc1decac9ce77334904fbdf222a'
SOURCE='c221b0e4cc28f1ed935d84dd603eae8d7c60d85eb58c45d5039c5fb0da8c83b3'
LOCK=Path('results/r6-lock-v1.1')
RUN=Path('results/r6-evaluation-v1.1')

def partition(rows,ids):
    labels=defaultdict(set)
    types=defaultdict(set)
    for row in rows:
        key=row['NORAD_CAT_ID']
        check(row['OBJECT_ID'].startswith(FAMILY),'launch changed')
        labels[key].add(row['OBJECT_ID'])
        types[key].add(row['OBJECT_TYPE'])
    check(set(ids)==set(labels) and len(ids)==77,'inventory drift')
    unknown={k for k,t in types.items() if t=={'UNKNOWN','DEBRIS'}}
    conflict={k for k,t in labels.items() if len(t)>1}
    check(len(unknown)==14 and conflict=={'100564','100565'} and not unknown&conflict,'amendment mismatch')
    check(all(types[k]=={'DEBRIS'} for k in set(ids)-unknown),'unclassified type')
    retained=sorted(set(ids)-unknown-conflict,key=int)
    check(len(retained)==61 and len({next(iter(labels[k])) for k in retained})==61,'ambiguous sample')
    return dict(unknown=sorted(unknown),conflict=sorted(conflict),retained=retained)

def prepare():
    check(not RUN.exists(),'one attempt only')
    v1.verify(v1.LOCK,BASE)
    receipt=json.loads((v1.RUN/'receipt.json').read_text())
    v1.authorize(receipt,BASE)
    check(receipt['r3_csv_sha256']==SOURCE,'v1 source mismatch')
    ids=v1.membership()
    data=Path('data/raw/space-track/sealed-r6/2026-051.csv').read_bytes()
    check(digest(data)==SOURCE,'source changed')
    rows=list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline='')))
    spec=dict(version='R6.1',family=FAMILY,v1_manifest=BASE,source=SOURCE,
        change='Exclude all records for the 14 UNKNOWN and two conflicting designator IDs. No other changes.',
        adapter=digest(Path(__file__).read_bytes()),**partition(rows,ids))
    return spec,rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['lock','execute'])
    p.add_argument('--digest')
    args=p.parse_args()
    torch.set_num_threads(1)
    spec,rows=prepare()
    if args.action=='lock':
        LOCK.mkdir(exist_ok=False)
        print(dump(LOCK/'manifest.json',spec))
        print(spec['unknown'],spec['conflict'],len(spec['retained']))
        return
    raw=(LOCK/'manifest.json').read_bytes()
    check(digest(raw)==args.digest and json.loads(raw)==spec,'lock drift')
    receipt=json.loads((LOCK/'authorization.json').read_text())
    v1.authorize(receipt,args.digest)
    check(receipt['r3_csv_sha256']==SOURCE and receipt['version']=='R6.1','authorization mismatch')
    ids=spec['retained']
    selected=[row for row in rows if row['NORAD_CAT_ID'] in ids]
    RUN.mkdir(exist_ok=False)
    dump(RUN/'receipt.json',receipt)
    summary=v1.evaluate(selected,ids,FAMILY,RUN)
    dump(RUN/'complete.json',dict(manifest=args.digest,source=SOURCE,
        summary=digest((RUN/'summary.json').read_bytes())))
    print(summary['horizons'][30]['decision'])

if __name__=='__main__':main()

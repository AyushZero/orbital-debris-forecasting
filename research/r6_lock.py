"""Technical lock. Build and verify are offline and never open a reserve or its seal."""
import argparse,csv,hashlib,io,json,platform,sys
from pathlib import Path
from importlib.metadata import version
import torch
from research.r6_evaluate import evaluate,dump
from research.r6_models import FOLDS,transfer_data
from research.r6_preflight import synthetic

ROOT=Path('results')
DRAFT=ROOT/'r6-protocol-v1/draft.json'
LOCK=ROOT/'r6-lock-v1'
RUN=ROOT/'r6-evaluation-v1'
FAMILY='2026-051'
INVENTORY=ROOT/'r12-v1'
POLICY=dict(family=FAMILY,allow_other_families=False,scope='catalogue launch family only',
    membership='frozen R1 SATCAT debris inventory, require exact query ID set and no prior hits',
    prefix='first archived epoch plus 14 days inclusive, creation <= cutoff, latest available revision',
    min_distinct=3,min_span_days=7,reference='nearest within inclusive 1 day, earlier tie, first revision, TEME epoch WGS72',
    primary_days=30,descriptive_days=[90,180],minimum_pairs=30,failed_km=20000,
    model='shared relaxation ODE, arithmetic parameter mean over 3 folds x 5 seeds',
    controls=['sgp4','least_squares'],secondary='anchored, 15 gated pairs, ceil(2*actual_days) steps',
    coverage='descriptive 80% original SGP4 transfer, rank window ceil(2 sqrt(N)), higher quantile',
    bootstrap='paired ID difference of medians, sorted numeric IDs, 10000 percentile 95%, default_rng 606',
    pass_rule='both deltas and upper endpoints <0, p90 <=1.05 times each control, no extra failures',
    tracking='no independent ephemeris in this lock',reruns='none within this version',
    verify='python -m research.r6_lock verify --digest <manifest SHA256>',
    execution='only after explicit authorization, separate approval receipt binding manifest and R3 CSV digest')

def digest(data):return hashlib.sha256(data).hexdigest()

def check(ok,msg):
    if not ok:raise ValueError(msg)

def training():
    result={}
    for f in FOLDS:
        for directory,suffix in [('memory',''),('ident','_individual'),('phase','_point')]:
            path=ROOT/f'cloud-{directory}-v1'/(f+suffix+'.json')
            fit=json.loads(path.read_text())
            ids=sorted(set(fit['ids']),key=int)
            nets=fit['nets']['shared'] if directory=='memory' else fit['nets']
            check(len(nets)==5 and ids,'invalid fit')
            result[path.as_posix()]=ids
    return result

def manifest():
    check(__debug__,'optimized mode disallowed')
    draft=json.loads(DRAFT.read_text())
    check(digest(DRAFT.read_bytes())=='440323947843c9f83cd04e3566255d13862441f2fc4304e6fa9852f9d715a71c','draft changed')
    files={Path(p) for p in draft['hashes']}
    for p,h in draft['hashes'].items():check(digest(Path(p).read_bytes())==h,'drift '+p)
    files.update([DRAFT,INVENTORY/'exposure.csv',ROOT/'delft-v1/density.json',
        Path('tests/test_r6_preflight.py'),Path('tests/test_r6_lock.py'),Path('research/r6_lock.py')])
    files.update(ROOT/f'cloud-alt-v1/original_{f}_controls.csv' for f in FOLDS)
    for name,module in tuple(sys.modules.items()):
        if name.startswith(('research.','debris.')) and getattr(module,'__file__',None):
            files.add(Path(module.__file__).resolve().relative_to(Path.cwd().resolve()))
    for package in ['sgp4','pymsis']:
        base=Path('.deps')/package
        for ext in ['*.py','*.pyd','*.parm']:
            files.update(base.glob(ext))
    hashes={p.as_posix():digest(p.read_bytes()) for p in sorted(files)}
    return dict(version=1,policy=POLICY,files=hashes,python=platform.python_version(),
        packages={p:version(p) for p in ['torch','numpy','scipy','pandas','sgp4','pymsis']},
        training_ids=training(),platform=platform.machine(),threads=1)

def verify(folder,expected):
    path=folder/'manifest.json'
    raw=path.read_bytes()
    check(digest(raw)==expected,'wrong manifest digest')
    check(json.loads(raw)==manifest(),'environment, policy or input drift')
    synthetic()
    for h,n in [(30,4203),(90,3700),(180,3254)]:
        check(len(transfer_data(h)[0])==n,'transfer pool drift')

def csvrows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def membership():
    ids=[r['id'] for r in csvrows(INVENTORY/'quarantine.csv') if r['launch']==FAMILY]
    query,=[r for r in csvrows(INVENTORY/'queries.csv') if r['family']==FAMILY]
    requested=query['url'].split('/NORAD_CAT_ID/')[1].split('/')[0].split(',')
    check(len(ids)==len(set(ids))==int(query['n'])==77 and sorted(requested)==sorted(ids),'membership changed')
    used=set().union(*training().values())
    used.update(r['id'] for r in csvrows(INVENTORY/'exposure.csv'))
    check(used.isdisjoint(ids),'development overlap')
    return ids

def prior_digest(data):
    # Accept unambiguous family-tagged metadata only.
    candidates=set()
    def walk(obj):
        if isinstance(obj,dict):
            if obj.get('family')==FAMILY and 'sha256' in obj:candidates.add(obj['sha256'])
            if FAMILY in obj:
                v=obj[FAMILY]
                if isinstance(v,str):candidates.add(v)
                elif isinstance(v,dict) and 'sha256' in v:candidates.add(v['sha256'])
            for v in obj.values():walk(v)
        elif isinstance(obj,list):
            for v in obj:walk(v)
    walk(data)
    check(len(candidates)==1,'ambiguous or missing R3 family seal')
    return candidates.pop()

def authorize(receipt,expected):
    check(receipt.get('family')==FAMILY and receipt.get('manifest')==expected and
          receipt.get('explicit_user_authorization') is True and
          len(receipt.get('r3_csv_sha256',''))==64,'missing or invalid explicit authorization')

def execute(expected):
    # No receipt is generated by build, verify, or any other project code.
    check(not RUN.exists(),'one-shot output already exists')
    receipt=json.loads((LOCK/'authorization.json').read_text())
    authorize(receipt,expected)
    verify(LOCK,expected)
    ids=membership()
    seal=prior_digest(json.loads((ROOT/'r3-v1/reserve.json').read_text(encoding='utf-8-sig')))
    check(seal==receipt['r3_csv_sha256'],'prior seal mismatch')
    data=Path('data/raw/space-track/sealed-r6/2026-051.csv').read_bytes()
    check(digest(data)==seal,'export changed')
    RUN.mkdir(exist_ok=False)
    dump(RUN/'receipt.json',receipt)
    rows=csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline=''))
    summary=evaluate(rows,ids,FAMILY,RUN)
    dump(RUN/'complete.json',dict(manifest=expected,source=seal,
        summary=digest((RUN/'summary.json').read_bytes())))
    print(summary['horizons'][30]['decision'])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['build','verify','execute'])
    p.add_argument('--digest')
    args=p.parse_args()
    torch.set_num_threads(1)
    if args.action=='build':
        spec=manifest()
        LOCK.mkdir(exist_ok=False)
        h=dump(LOCK/'manifest.json',spec)
        verify(LOCK,h)
        print(h,len(spec['files']),'file hashes')
    else:
        check(args.digest and len(args.digest)==64,'pinned digest required')
        if args.action=='verify':
            verify(LOCK,args.digest)
            print('offline verified')
        else:execute(args.digest)

if __name__=='__main__':main()

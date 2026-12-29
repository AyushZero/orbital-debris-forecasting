"""Fixed-weight forecasts for four non-fragment transfer objects. No precise positions."""
from datetime import date,datetime,timezone
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import torch
from types import SimpleNamespace
from research.precise_gp import IDS,OUT
from research.precise_fetch import DAYS
from research.pass_replay import sgp
from research.decay_audit import inputs,parameters,evolve,FOLDS

DAY=86400
LEADS=(.5,1,3,7,30,90,180)
TIMES=np.arange(-3600,3601,60)
SENT=Path('data/raw/sentinel-precise')


def center(day):
    return datetime.combine(day,datetime.min.time(),timezone.utc).timestamp()+43200-18


def sentinel():
    files={}
    for f in sorted(SENT.glob('S1A*.EOF')):
        day=datetime.strptime(f.stem.split('_')[-1][:8],'%Y%m%d').date()
        files[date.fromordinal(day.toordinal()-1)]=f
    return files


def history(data,cutoff):
    ts=sorted(t for t in data if cutoff-14*DAY<=t<=cutoff)
    if not ts or ts[-1]-ts[0]<7*DAY or cutoff-ts[-1]>DAY:
        return None
    return dict(times=ts,history=[data[t] for t in ts])


@torch.no_grad()
def learned(rows,clocks,times=TIMES):
    s=inputs(rows)[0]
    models={}
    for fold in FOLDS:
        ctx=SimpleNamespace(s=s,ids=np.array([r['id'] for r in rows]),family=np.full(len(rows),fold))
        for m,z in parameters(rows,ctx).items():
            models.setdefault(m,[]).append(z)
    offsets=clocks-np.array([r['times'][-1] for r in rows])
    d=s.new_tensor((offsets[:,None]+times)/DAY).flatten()
    assert d.min()>0
    for m,values in models.items():
        z=torch.stack(values).mean(0)
        p,v,valid=evolve(s.repeat_interleave(len(times),0),d,z.repeat_interleave(len(times),0))
        y=torch.cat([p,v],1).numpy().reshape(len(rows),len(times),6)
        y[~valid.numpy().reshape(len(rows),-1).all(1)]=np.nan
        yield m,y


def catalogue():
    gp={k:{} for k in IDS}
    for year in (2022,2023):
        for k,records in json.loads((OUT/f'{year}.json').read_text()).items():
            for t,pair in records.items():
                if datetime.fromtimestamp(float(t),timezone.utc).year==year:
                    gp[k][float(t)]=pair
    return gp


def run(out):
    torch.set_num_threads(1)
    out.mkdir(exist_ok=False)
    gp=catalogue()
    rows=[]
    ledger=[]
    for k,sat in IDS.items():
        data=gp[k]
        for day in (DAYS if sat!='S1A' else sentinel()):
            clock=center(day)
            nearest=min(data,key=lambda t:abs(t-clock))
            for lead in LEADS:
                cutoff=clock-lead*DAY
                prefix=history(data,cutoff)
                entry=dict(id=k,sat=sat,date=str(day),lead=lead,clock=clock,ok=prefix is not None)
                ledger.append(entry)
                if prefix is None:
                    continue
                entry.update(origin=prefix['times'][-1],gp_epoch=nearest if abs(nearest-clock)<=DAY/4 else None,
                             index=len(rows))
                rows.append(dict(**entry,**prefix))
    (out/'ledger.json').write_text(json.dumps(ledger))
    predictions=dict(learned(rows,np.array([r['clock'] for r in rows])))
    for method in ['sgp4','near']:
        records=[]
        for r in rows:
            pair=r['history'][-1] if method=='sgp4' else gp[r['id']].get(r['gp_epoch'])
            records.append(sgp([pair],r['clock']+TIMES)[:,0])
        predictions[method]=np.stack(records)
    target=out/'predictions.npz'
    np.savez(target,**predictions)
    (out/'sha256').write_text(hashlib.sha256(target.read_bytes()).hexdigest())
    print(len(rows),len(ledger),{m:int(np.isfinite(v).all((1,2)).sum()) for m,v in predictions.items()})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)

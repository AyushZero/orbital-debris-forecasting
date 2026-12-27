"""Quarantine OMM CSVs. Only read identity, creation and epoch, never propagate reserve rows."""
from research.r12_inventory import OUT,RAW,csvout
from datetime import datetime,timezone
import csv,json,hashlib
from bisect import bisect_left,bisect_right

STORE=RAW/'sealed-r6'
GROUPS={'2026-051':'2026-07-01','1988-078':'2026-09-01','2026-128':'2026-06-01'}
def groups():
    with (OUT/'quarantine.csv').open() as src:
        rows=list(csv.DictReader(src))
    return {g:sorted(r['id'] for r in rows if r['launch']==g) for g in GROUPS}

def instant(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()/86400

def inspect_file(path,g,ids):
    tracks={i:set() for i in ids}
    with path.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            i=r['NORAD_CAT_ID']
            if i not in tracks or not r['OBJECT_ID'].startswith(g):raise ValueError('quarantine mismatch')
            tracks[i].add((instant(r['EPOCH']),instant(r['CREATION_DATE'])))
    counts={h:0 for h in (30,90,180)}
    prefixes=0
    for track in tracks.values():
        if not track:continue
        end=min(t for t,_ in track)+14
        past=sorted(set(t for t,c in track if max(t,c)<=end))
        if len(past)<3 or past[-1]-past[0]<7:continue
        prefixes+=1
        times=sorted(set(t for t,c in track))
        for h in counts:
            counts[h]+=int(bisect_left(times,end+h-1)<bisect_right(times,end+h+1))
    return dict(family=g,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),prefixes=prefixes,possible=counts)

def main():
    STORE.mkdir(exist_ok=True)
    queries=[]
    for g,ids in groups().items():
        url='https://www.space-track.org/basicspacedata/query/class/gp_history/NORAD_CAT_ID/'+','.join(ids)+'/EPOCH/%3E'+GROUPS[g]+'/orderby/NORAD_CAT_ID%20asc,EPOCH%20asc/format/csv'
        path=STORE/(g+'.csv')
        queries.append(dict(family=g,file=str(path),n=len(ids),url=url))
        if path.exists():
            result=inspect_file(path,g,ids)
            with (OUT/(g+'-sealed.json')).open('x') as f:json.dump(result,f)
    if not (OUT/'queries.csv').exists():csvout('queries.csv',queries)
if __name__=='__main__':main()

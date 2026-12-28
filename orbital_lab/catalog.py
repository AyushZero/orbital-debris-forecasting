"""Public, display-only active catalogue. Never read local research inputs."""
import hashlib
import json
import os
from pathlib import Path
import re
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

URL='https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=JSON'
CACHE=Path('results/odyssey-live')
BLOCKED=('1988-078','2026-128','2026-051','2024-140')
TTL=7200

def eligible(row):
    if not isinstance(row,dict):return False
    launch=str(row.get('OBJECT_ID',''))
    return (re.fullmatch(r'[0-9]{4}-[0-9]{3}[A-Z]+',launch) is not None
            and not launch.startswith(BLOCKED) and str(row.get('NORAD_CAT_ID','')).isdigit()
            and str(row.get('OBJECT_TYPE','PAYLOAD')).upper() in ('PAYLOAD','UNKNOWN')
            and ' DEB' not in str(row.get('OBJECT_NAME','')).upper())

def fetch():
    with urlopen(Request(URL,headers={'User-Agent':'Odyssey/1.0 educational orbit viewer'}),timeout=24) as resp:
        raw=resp.read(32_000_001)
        if len(raw)>32_000_000:raise ValueError('Oversize GP feed')
        records=json.loads(raw)
    if not isinstance(records,list):raise ValueError('Invalid active GP feed')
    return [r for r in records if eligible(r)]

def load(snapshot=None):
    CACHE.mkdir(parents=True,exist_ok=True)
    if snapshot is not None and not re.fullmatch('[a-f0-9]{64}',str(snapshot)):
        raise ValueError('Invalid snapshot')
    now=time.time()
    latest=CACHE/'latest.json'
    info=json.loads(latest.read_text()) if latest.exists() else {}
    warning=None
    if snapshot is None and now-info.get('fetched',0)>=TTL:
        attempt=CACHE/'attempt'
        if not attempt.exists() or now-attempt.stat().st_mtime>=TTL:
            attempt.touch()
            try:
                rows=fetch()
                if len(rows)<100:raise ValueError('Incomplete catalogue')
                content=json.dumps(dict(fetched=now,rows=rows),separators=(',',':')).encode()
                key=hashlib.sha256(content).hexdigest()
                (CACHE/(key+'.json')).write_bytes(content)
                info=dict(fetched=now,snapshot=key)
                tmp=CACHE/'latest.tmp'
                tmp.write_text(json.dumps(info))
                os.replace(tmp,latest)
            except (ValueError,OSError,HTTPError,URLError) as ex:
                warning='Refresh failed: '+str(ex)[:100]
        else:warning='Offline cache · retry deferred'
    key=snapshot or info.get('snapshot')
    if not key:raise ValueError(warning or 'No public snapshot available')
    if not re.fullmatch('[a-f0-9]{64}',str(key)):raise ValueError('Invalid cache key')
    path=CACHE/(key+'.json')
    if not path.exists():raise ValueError('Catalogue snapshot unavailable')
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=key:raise ValueError('Catalogue checksum mismatch')
    obj=json.loads(data)
    return key,obj['fetched'],[r for r in obj['rows'] if eligible(r)],warning

if __name__=='__main__':
    key,stamp,rows,warning=load()
    print(key,stamp,len(rows),warning)
    print(list(rows[0]))
    print(max(r['EPOCH'] for r in rows))

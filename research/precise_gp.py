"""Extract four active spacecraft only, rejecting inconsistent duplicate epochs."""
import json
from pathlib import Path
from zipfile import ZipFile
from sgp4.io import verify_checksum
from sgp4.api import Satrec
from collections import Counter

OUT=Path('results/precise-gp-v1')
IDS={'39452':'A','39451':'B','39453':'C','39634':'S1A'}


def run(ids=IDS,out=OUT):
    out.mkdir(exist_ok=False)
    allowed={k.encode() for k in ids}
    counts=Counter()
    for year in (2023,2022):
        data={k:{} for k in ids}
        conflicts=set()
        with ZipFile(f'data/raw/space-track/tle{year}.txt.zip') as z,z.open(f'tle{year}.txt') as f:
            for a in f:
                if a[:2]!=b'1 ' or a[2:7] not in allowed:
                    continue
                b=next(f)
                k=a[2:7].decode()
                if b[:7]!=b'2 '+a[2:7] or not a[68:69].isdigit() or not b[68:69].isdigit():
                    counts['format']+=1
                    continue
                pair=[x[:69].decode() for x in (a,b)]
                try:
                    verify_checksum(*pair)
                except ValueError:
                    counts['checksum']+=1
                    continue
                sat=Satrec.twoline2rv(*pair)
                t=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*86400
                if not 1654041600<=t<1704067200:
                    continue
                if t in data[k] and data[k][t]!=pair:
                    conflicts.add((k,t))
                data[k][t]=pair
        for k,t in conflicts:
            del data[k][t]
        print(year,counts,len(conflicts),[(k,len(d),next(iter(d.values()))[0][:25] if d else '') for k,d in data.items()],flush=True)
        (out/f'{year}.json').write_text(json.dumps(data))


if __name__=='__main__':
    run()

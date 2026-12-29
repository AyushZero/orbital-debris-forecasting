"""Download only public NASA Table 3 issue months, never satellite records."""
import argparse,calendar,hashlib,json,re,time
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
import pandas as pd

SOURCE='https://www.nasa.gov/solar-cycle-progression-and-forecast/archived-forecast/'


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.table={}

    def handle_starttag(self,tag,attrs):
        href=dict(attrs).get('href') or ''
        m=re.search(r'/([a-z]{3})([0-9]{4})f10(?:_prd)?\.txt(?:\?|$)',href.lower())
        if tag=='a' and m and href.startswith('https://www.nasa.gov/'):
            month=list(calendar.month_abbr).index(m[1].title())
            self.table[f'{m[2]}-{month:02}']=href


def fetch(audit,out):
    times=pd.read_csv(audit/'objects.csv',usecols=['origin']).origin
    months=sorted(set((pd.to_datetime(times,unit='D').dt.to_period('M')-1).astype(str)))
    links=Links()
    links.feed(urlopen(SOURCE,timeout=30).read().decode())
    out.mkdir(parents=True,exist_ok=True)
    manifest={}
    for issue in months:
        if issue not in links.table:
            print('missing',issue,flush=True)
            continue
        file=out/(issue+'.txt')
        if not file.exists():
            raw=urlopen(links.table[issue],timeout=20).read()
            if b'TABLE 3' not in raw.upper() or len(raw)>200000:
                raise ValueError((issue,raw[:60]))
            with file.open('xb') as f:f.write(raw)
            time.sleep(.2)
        manifest[issue]=dict(url=links.table[issue],sha256=hashlib.sha256(file.read_bytes()).hexdigest())
        print(issue,end=' ',flush=True)
    if len(months)!=len(manifest):raise ValueError('Incomplete coverage')
    with (out/'manifest.json').open('x') as f:json.dump(manifest,f,indent=2)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--audit',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    fetch(args.audit,args.out)

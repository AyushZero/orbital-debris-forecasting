"""Download independent density observations into an isolated archive."""
from datetime import date, timedelta
from research import cloud_observations as grace, cloud_alt_download as swarm
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
RAW=Path('data/raw/transfer-v1')

def run():
    RAW.mkdir(exist_ok=True)
    grace.RAW=swarm.RAW=RAW
    files=json.load(grace.urlopen(grace.URL,timeout=60))['files']
    selected=[f for f in files if f['key'] in {
        f'Density_graceA_3deg_{y}_v2.3.ascii.tar.gz' for y in (2011,2012)}]
    assert len(selected)==2
    for f in selected:
        grace.fetch(f)
    start=date(2014,1,1)
    days=[start+timedelta(days=k) for k in range(0,(date(2021,1,1)-start).days,6)]
    with ThreadPoolExecutor(4) as pool:
        print('Swarm-B',sum(pool.map(swarm.get,days)),len(days))

if __name__=='__main__':
    run()

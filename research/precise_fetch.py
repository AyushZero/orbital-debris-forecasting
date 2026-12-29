"""Public ESA Swarm orbit products, isolated from GP inputs."""
from datetime import date,timedelta
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import time

RAW=Path('data/raw/precise-pair-v1')
DAYS=[date(2023,m,d) for m in range(1,13) for d in (5,15,25)]
URL='https://swarm-diss.eo.esa.int/?do=download&file=swarm/Level2daily/Latest_baselines/POD/'


def name(day,sat,kind):
    return f'SW_OPER_SP3{sat}{kind}_2__{day-timedelta(days=1):%Y%m%d}T235942_{day:%Y%m%d}T235942_0203.ZIP'


def get(args):
    day,sat,kind=args
    file=name(day,sat,kind)
    path=RAW/file
    for i in range(3):
        try:
            data=path.read_bytes() if path.exists() else urlopen(
                URL+('RD' if kind=='COM' else 'KIN')+'/Sat_'+sat+'/'+file,timeout=40).read()
            with ZipFile(BytesIO(data)) as z:
                assert z.testzip() is None
            if not path.exists():
                with path.open('xb') as f:
                    f.write(data)
            return True
        except Exception as exc:
            if i==2:
                print(file,exc,flush=True)
                return False
            time.sleep(2)


if __name__=='__main__':
    RAW.mkdir(exist_ok=True)
    jobs=[(d,s,k) for d in DAYS for s in 'ACB' for k in ('COM','KIN')]
    with ThreadPoolExecutor(4) as pool:
        print(sum(pool.map(get,jobs)),len(jobs))

"""ESA Swarm-A precise orbit density sample every four days."""
from research.cloud_observations import RAW,ThreadPoolExecutor,urlopen
from datetime import date,timedelta
from zipfile import ZipFile
from io import BytesIO

URL = "https://swarm-diss.eo.esa.int/?do=download&file=swarm/Level2daily/Latest_baselines/DNS/POD/Sat_A/"


def get(day):
    name = f"SW_OPER_DNSAPOD_2__{day:%Y%m%d}T000000_{day:%Y%m%d}T235930_0301.ZIP"
    path = RAW/name
    if path.exists():
        return True
    try:
        data = urlopen(URL+name,timeout=18).read()
        with ZipFile(BytesIO(data)) as z:
            assert z.testzip() is None
        path.write_bytes(data)
        return True
    except Exception as e:
        print(day,e,flush=True)
        return False


if __name__=="__main__":
    RAW.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        print(sum(pool.map(get,[date(2021,10,15)+timedelta(days=i) for i in range(0,380,4)])))

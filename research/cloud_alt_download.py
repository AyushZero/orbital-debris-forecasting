"""ESA Swarm-B precise orbit density sample every four days."""
from research.cloud_observations import RAW,ThreadPoolExecutor,urlopen
from datetime import date,timedelta
from zipfile import ZipFile
from io import BytesIO

RAW = RAW/"higher"
URL = "https://swarm-diss.eo.esa.int/?do=download&file=swarm/Level2daily/Latest_baselines/DNS/POD/Sat_B/"


def get(day):
    name = f"SW_OPER_DNSBPOD_2__{day:%Y%m%d}T000000_{day:%Y%m%d}T235930_0301.ZIP"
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


def grace():
    import json
    from research.cloud_observations import URL as record,fetch
    files = json.load(urlopen(record,timeout=60))["files"]
    selected = [f for f in files if f["key"].startswith("Density_graceA_3deg_")
                and f["key"].endswith(".ascii.tar.gz") and 2006<=int(f["key"].split("_")[3])<=2010]
    assert len(selected)==5
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,selected))


if __name__=="__main__":
    import sys
    if "grace" in sys.argv:
        grace()
        sys.exit(0)
    RAW.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        print(sum(pool.map(get,[date(2021,10,15)+timedelta(days=i) for i in range(0,380,4)])))

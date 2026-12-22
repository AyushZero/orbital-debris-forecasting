"""Fetch annual CHAMP 3-degree densities. Verify publisher checksums."""
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib,json

RAW = Path("data/raw/cloud-observations")
URL = "https://zenodo.org/api/records/13287614"


def fetch(f):
    RAW.mkdir(parents=True,exist_ok=True)
    file = RAW/f["key"]
    if not file.exists():
        data = urlopen(f["links"]["self"],timeout=90).read()
    else:
        data = file.read_bytes()
    assert "md5:"+hashlib.md5(data).hexdigest()==f["checksum"]
    if not file.exists():
        file.write_bytes(data)
    print(file,len(data),flush=True)


if __name__=="__main__":
    RAW.mkdir(exist_ok=True)
    files = json.load(urlopen(URL,timeout=25))["files"]
    selected = [f for f in files if f["key"].startswith("Density_champ_3deg_")
                and f["key"].endswith(".ascii.tar.gz") and 2006<=int(f["key"].split("_")[3])<=2010]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,selected))

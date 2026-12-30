"""Public monthly normal points, downloaded without credentials or archive changes."""
import ftplib,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

IDS={'27944':'larets','07646':'starlette','22824':'stella','27386':'envisat'}
RAW=Path('data/raw/passive-slr-v1')


def download(sat,version2=False):
    extra=sat=='envisat' or version2
    folder='/pub/slr/data/npt_crd'+('_v2' if extra else '')+'/'+sat+'/2023'
    for attempt in range(3):
        try:
            with ftplib.FTP('edc.dgfi.tum.de',timeout=45) as f:
                f.login()
                f.cwd(folder)
                f.voidcmd('TYPE I')
                for m in ((3,5,9,10) if sat=='envisat' else range(1,13)):
                    p=RAW/f'{sat}_2023{m:02d}.{"np2" if extra else "npt"}'
                    expected=f.size(p.name)
                    if not p.exists():
                        data=bytearray()
                        f.retrbinary('RETR '+p.name,data.extend)
                        if not data or len(data)!=expected:
                            raise ValueError(p)
                        with p.open('xb') as stream:
                            stream.write(data)
                    if p.stat().st_size!=expected:
                        raise ValueError(p)
                return sat
        except Exception as e:
            print(sat,attempt,e,flush=True)
            if attempt==2:
                raise


if __name__=='__main__':
    RAW.mkdir(exist_ok=True)
    import sys
    extra='--v2' in sys.argv
    with ThreadPoolExecutor(2) as pool:
        print(list(pool.map(lambda s:download(s,extra),[s for s in IDS.values() if not extra or s!='envisat'])))

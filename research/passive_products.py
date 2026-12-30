"""Collect date-matched ILRSA station solutions and NSGF rapid orbit estimates."""
from datetime import date,timedelta
from research.passive_fetch import RAW,IDS,download,ftplib,ThreadPoolExecutor
from research.precise_fetch import DAYS
import gzip


def group(paths):
    with ftplib.FTP('edc.dgfi.tum.de',timeout=45) as f:
        f.login()
        for path in paths:
            name=RAW/path.split('/')[-1]
            if name.exists():
                gzip.decompress(name.read_bytes())
                continue
            data=bytearray()
            try:
                f.retrbinary('RETR /pub/slr/products/'+path,data.extend)
            except ftplib.error_perm as e:
                print(name,e,flush=True)
                continue
            gzip.decompress(data)
            with name.open('xb') as stream:
                stream.write(data)


if __name__=='__main__':
    RAW.mkdir(exist_ok=True)
    download('envisat')
    dates=[date(2023,1,7)+timedelta(weeks=i) for i in range(52)]
    files=[f'pos+eop/weekly/2023/{d:%y%m%d}/ilrsa.pos+eop.{d:%y%m%d}.v90.snx.gz' for d in dates]
    files.extend(f'orbits/rapid/{s}/2023/{d:%y%m%d}/nsgf.orb.{s}.{d:%y%m%d}.v000.sp3.gz'
                 for d in DAYS for s in IDS.values() if s!='envisat')
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(group,[files[i::2] for i in range(2)]))

"""Daily independent log residuals relative to the same lagged MSIS drivers."""
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import numpy as np
import cdflib
import pymsis
from research.cloud_observations import RAW,Path
from research.cloud_atmosphere import drivers,weather
from research.cloud_panel import save_csv

OUT = Path("results/cloud-alt-v1")


def observations(root=RAW, higher=None):
    higher = root/"higher" if higher is None else higher
    for file in sorted(root.glob("Density_graceA*.gz")):
        year = int(file.name.split("_")[3])
        with tarfile.open(file) as t:
            for item in t:
                if not item.name.endswith(".ascii"):
                    continue
                day = int(np.datetime64(str(year)+"-01-01").astype(int))+int(item.name[-9:-6])-1
                if day%3 or (year==2006 and day<int(np.datetime64("2006-10-01").astype(int))):
                    continue
                a = np.loadtxt(t.extractfile(item),skiprows=2,ndmin=2)
                if len(a)<80:
                    continue
                a = a[(a[:,16]>0)&(a[:,17]==0)&(a[:,15]>0)&(a[:,15]<a[:,11])]
                sec = a[:,2]-(14 if year<2009 else 15+int(day>=int(np.datetime64('2012-07-01').astype(int))))
                yield "GRACE-A",day,sec,a[:,5],a[:,4],a[:,6],a[:,11]
    for file in sorted(higher.glob("SW_OPER_DNSB*.ZIP")):
        with TemporaryDirectory() as tmp, ZipFile(file) as z:
            p = Path(tmp)/"data.cdf"
            p.write_bytes(z.read(next(k for k in z.namelist() if k.endswith(".cdf"))))
            with cdflib.CDF(p) as c:
                ts = cdflib.cdfepoch.to_datetime(c.varget("time")).astype("datetime64[s]").astype(int)
                day = int(ts[0]//86400)
                good = c.varget("validity_flag")==0
                row = "Swarm-B",day,ts[good]%86400,c.varget("longitude")[good],c.varget("latitude")[good],c.varget("altitude")[good]/1000,c.varget('density')[good]
            del c
            yield row


def baseline(days,logs,day,window):
    # Leave one more full day for delivery. No backfill from the future.
    sample = logs[(days>=day-window-1)&(days<day-1)]
    if len(sample)<3:
        return 0.,0.,len(sample)
    med = np.median(sample)
    return med,1.4826*np.median(abs(sample-med)),len(sample)


def build():
    OUT.mkdir(exist_ok=True)
    records = []
    for source,day,sec,lon,lat,h,rho in observations():
        keep = np.where((sec>=0)&(sec<86400)&(rho>0)&(rho<1e-8)&(h>200)&(h<650)&
                        (abs(lat)<=90)&(abs(lon)<=360))[0]
        if len(keep)<80 or np.ptp(sec[keep])<18*3600:
            continue
        k = keep[np.linspace(0,len(keep)-1,128,dtype=int)] if len(keep)>128 else keep
        f,avg,ap = drivers([day],weather()[0])[0]
        times = (day*86400+sec[k]).astype("datetime64[s]")
        ref = pymsis.calculate(times,lon[k],lat[k],h[k],f107s=np.full(len(k),f),
              f107as=np.full(len(k),avg),aps=np.full((len(k),7),ap),version=2.0)[:,0]
        r = np.log(rho[k]/ref)
        assert np.isfinite(r).all()
        records.append(dict(source=source,day=day,n=len(k),height=np.median(h[k]),log_ratio=np.median(r)))
    for source in ("GRACE-A","Swarm-B"):
        group = sorted([r for r in records if r["source"]==source],key=lambda r:r["day"])
        days = np.array([r["day"] for r in group])
        logs = np.array([r["log_ratio"] for r in group])
        assert np.all(np.diff(days)>0) and len(days)>0
        for row in group:
            for window in (28,84):
                row[f"pred{window}"],_,row[f"count{window}"] = baseline(days,logs,row["day"],window)
        mask = np.array([r["count28"]>=3 for r in group])
        print(source,len(group),mask.sum(),np.exp(np.median(logs)),
              [np.mean(abs(logs[mask]-np.array([r.get(key,0) for r in group])[mask])) for key in ("zero","pred28","pred84")])
    save_csv(OUT/"daily.csv",records)


if __name__=="__main__":
    build()

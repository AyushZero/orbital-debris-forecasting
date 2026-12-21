"""Relative density change on consecutive 24h windows. Keep pre-2007 training cutoff."""
from pathlib import Path
import json
import numpy as np
from research.delft_density import measurements,features
ROOT=Path("results/coupled-v1")


def design(x):
    _,flux,ap,short,day,prev,peak,diff,trend=x
    return [*x,max(0,peak-3),max(0,ap-3),max(0,day-prev),
            (day-prev)*flux,(short-day)*day,day*day,peak-day,abs(diff),peak*day]


def fit():
    bins=measurements()
    rows=[]
    for sat,b in sorted(bins):
        if not all((sat,i) in bins for i in range(b-8,b+8)):
            continue
        y=np.mean([bins[sat,b+i]-bins[sat,b-8+i] for i in range(8)])
        rows.append([b,y,*design(features(b))])
    data=np.array(rows)
    cut=int(np.datetime64("2007-01-01").astype(int))*8
    tr=data[:,0]+7<cut
    x,y=data[:,2:],data[:,1]
    X=x[tr]
    beta=np.linalg.solve(X.T@X+10*np.eye(X.shape[1]),X.T@y[tr])
    old=json.loads(Path("results/delft-v1/density.json").read_text())
    for mask in [data[:,0]-8>=cut,(data[:,0]-8>=cut)&(x[:,6]>=np.log1p(48))]:
        print(mask.sum(),[np.mean(abs(y[mask]-p[mask])) for p in [x[:,:9]@old,x@beta]])
    (ROOT/"rho.json").write_text(json.dumps(beta.tolist()))


if __name__=="__main__":
    fit()

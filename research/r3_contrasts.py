"""Descriptive paired parent-stratified intervals on reused development objects."""
import numpy as np
import pandas as pd
from research.r3_data import ROOT
from research.r3_audit import write
def run():
    scores=pd.read_csv(ROOT/'objects.csv')
    out=[]
    pairs=[('exposure','legacy'),('decay','exposure'),('decay','unit'),('decay','direct'),('decay','calibrated'),
           ('decay','sgp4'),('peer','empty'),('peer','shuffled'),('peer','sgp4'),('decay','least_squares')]
    rng=np.random.default_rng(363)
    for (panel,h),df in scores.groupby(['panel','h']):
        df=df.reset_index(drop=True)
        groups=list(df.groupby('cloud').indices.values())
        ix=np.concatenate([rng.choice(g,(2000,len(g))) for g in groups],1)
        for a,b in pairs:
            if b=='shuffled' and panel=='original':continue
            x,y=df[a].values,df[b].values
            delta=np.median(x[ix],1)-np.median(y[ix],1)
            lo,hi=np.percentile(delta,[2.5,97.5])
            out.append(dict(panel=panel,h=h,model=a,control=b,n=len(x),wins=(x<y).sum(),
                ties=(x==y).sum(),delta=np.median(x)-np.median(y),lo=lo,hi=hi))
    write(out,'contrasts')
if __name__=='__main__':run()

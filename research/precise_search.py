"""Retrospective search only, never estimate representative recall from selected days."""
from research.precise_predict import catalogue,IDS,center,sgp,DAY
from research.precise_score import minimum
from datetime import date,timedelta
from itertools import combinations
import numpy as np
import pandas as pd

def search():
    gp=catalogue()
    rows=[]
    ids=list(IDS)[:3]
    for i in range(365):
        day=date(2023,1,1)+timedelta(days=i)
        for j in range(4):
            clock=center(day)+(j*6-9)*3600
            t=np.arange(-10800,10801,60.)
            states={}
            for k in ids:
                nearest=min(gp[k],key=lambda epoch:abs(epoch-clock))
                if abs(nearest-clock)<=DAY/2:
                    states[IDS[k]]=sgp([gp[k][nearest]],t+clock)[:,0]
            for a,b in combinations(sorted(states),2):
                result=minimum(np.stack([states[a],states[b]],axis=1),t)
                rows.append(dict(date=day,block=j,pair=a+b,km=result['km'],t=result['t']))
    d=pd.DataFrame(rows)
    d.to_csv('results/precise-search-v1.csv',mode='x',index=False)
    print(d.nsmallest(10,'km'),len(d[d.km<=25]))

if __name__=='__main__':
    search()

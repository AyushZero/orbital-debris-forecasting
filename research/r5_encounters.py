"""Circular, positive definite NASA test fixtures and independent finite-window checks."""
import json,re,sys
from pathlib import Path
import numpy as np
import pandas as pd
from research.encounter import plane,disk,analyze

OUT=Path('results/r5-v1')
URL='https://raw.githubusercontent.com/nasa/CARA_Analysis_Tools/4d1d54e69f8c425084c6b9dba0ff76ed9201badd/'

def pc(r,v,c,radius):
    B=plane(v)
    return disk(B@r,B@c@B.T,radius)

def cara():
    sys.path.insert(0,str(OUT/'vendor'))
    import xlrd
    text=(OUT/'Foster.m').read_text()
    def values(name):
        s=re.search(name+r'\s*=\s*\{([^}]+)\}',text)[1]
        return np.array([float(x) for x in re.findall(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',s)])
    r=values('r2')-values('r1')
    v=values('v2')-values('v1')
    cov=(values('cov1')+values('cov2')).reshape(3,3)
    actual=pc(r,v,cov,values('OmitronHBR')[0])
    rows=[dict(case='Omitron',actual=actual,reference=float(re.search(r'expSolution = ([^;]+)',text)[1]))]
    for i,(h,p) in enumerate(zip(values('AlfanoHBR'),values('AlfanoExpSolution')),1):
        s=xlrd.open_workbook(str(OUT/f'case{i}.xls')).sheet_by_index(0)
        def vec(n):return np.array(s.row_values(n)[:3],float)
        r=vec(22)-vec(4)
        v=vec(26)-vec(8)
        cov=np.stack([vec(30+j)+vec(12+j) for j in range(3)])
        rows.append(dict(case=i,actual=pc(r,v,cov,h),reference=p))
    df=pd.DataFrame(rows)
    assert len(df)==12
    df['relative']=abs(df.actual/df.reference-1)
    df['passed']=df.relative<=.001
    print(df.to_string(index=False))
    df.to_csv(OUT/'cara.csv',index=False,mode='x')

def controlled():
    results={}
    for name in ['encounter','encounter_edge','correlated']:
        data=json.loads(Path('examples/'+('encounter' if name=='correlated' else name)+'.json').read_text())
        if name=='correlated':
            c=np.array(data['covariance'])
            cross=.7*np.linalg.cholesky(c[:6,:6])@np.linalg.cholesky(c[6:,6:]).T
            c[:6,6:]=cross
            c[6:,:6]=cross.T
            data['covariance']=c.tolist()
        result=analyze(data,samples=262144,seed=505)
        results[name]=result
        print(name,result['plane_probability'],result['finite_window'],result['plane_warnings'])
    with (OUT/'controlled.json').open('x') as f:json.dump(results,f,indent=2)

if __name__=='__main__':
    cara()
    controlled()

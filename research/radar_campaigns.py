"""Aggregate sensor diagnostics. Detection events are not unique fragment IDs."""
import hashlib,subprocess,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
from research.radar_selection import OUT
SRC=Path('results/radar-source-v1')
# https://conference.sdo.esoc.esa.int/proceedings/neosst2/paper/38/NEOSST2-paper38.pdf
# Tables 1,2 and Fig 7. UTC in November 2021, seconds, km, detection events.
TIRA=[('17 14:38',887,600,800,86),('18 15:46',582,900,1100,52),('25 14:12',1617,500,750,161)]
# Kastinen et al. Table 1. https://www.diva-portal.org/smash/get/diva2%3A1707346/FULLTEXT02.pdf
# Retain inconsistent totals visibly, exclude from aggregate.
EISCAT=[('UHF',23,756,2,277,113,364),('UHF',25,598,5,304,80,209),
        ('UHF',29,1710,3,909,165,573),('ESR32',19,2718,19,2087,269,343),
        ('ESR32',23,772,8,500,71,93),('ESR42',25,396,9,263,39,85),('ESR42',29,923,21,673,123,106)]
# Digitizer calibration from figure axes and repeated bar pitch, pixels at 8192.
LAYOUT=[(91,1185,9,9.676,196),(1618,2712,3,4.8295,261),(3146,4239,7,3.3175,182)]

def histogram(mask,layout,scale):
    y,z,top,pitch,start=layout
    h=mask[y*scale:z*scale].mean(0)*top
    x=start+(np.arange(500)+.5)*pitch
    x=x[x<1768]
    v=h[(scale*x).astype(int)]
    if abs(v-v.round()).max()>.15:raise ValueError('Histogram alignment')
    return (x-58)/34.2,pitch/34.2,v.round().astype(int)

def digitize(pdf,scale):
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'bars'
        cmd=['pdftoppm','-f','6','-l','6','-singlefile','-png']
        for key,v in zip(['-scale-to','-x','-y','-W','-H'],[8192,780,1500,1800,4300]):
            cmd.extend([key,str(v*scale)])
        subprocess.run(cmd+[str(pdf),str(out)],check=True)
        with Image.open(out.with_suffix('.png')) as im:
            rgb=np.asarray(im)
            mask=rgb[:,:,2].astype('int16')-rgb[:,:,0]>25
        return [histogram(mask,k,scale) for k in LAYOUT]

def run():
    pdf=SRC/'tira.pdf'
    if hashlib.sha256(pdf.read_bytes()).hexdigest()!='92616916d8a5f97abec56f70914bf981499224a7e81a25db7b2f8b0470751722':
        raise ValueError('Unexpected paper version')
    first=pd.read_csv(OUT/'members.csv').query('cloud=="cosmos1408"')
    rows=[]
    for item,(x,dx,n),(_,_,check) in zip(TIRA,digitize(pdf,1),digitize(pdf,2),strict=True):
        np.testing.assert_array_equal(n,check)
        date,seconds,low,high,total=item
        if not 0<n.sum()<=total:raise ValueError('Check chart count')
        elapsed=(pd.Timestamp('2021-11-'+date)-pd.Timestamp('2021-11-15 02:47')).total_seconds()/86400
        rows.append(dict(utc=date,seconds=seconds,near_km=low,far_km=high,total=total,rate_min=60*total/seconds,
            gp_epochs_by_start=sum(first.age<=elapsed),zoom_count=n.sum(),bin_cm=dx,
            below11=n[x<11].sum(),lower=n[x+dx<11].sum(),upper=n[x-dx<11].sum()))
    a=pd.DataFrame(rows)
    a.to_csv(OUT/'tira.csv',index=False,mode='x')
    print(a.to_string(index=False))
    e=pd.DataFrame(EISCAT,columns=['sensor','day','total','linked','other','possible','unlinked_other'])
    e['residual']=e.total-e.iloc[:,3:].sum(axis=1)
    e.to_csv(OUT/'eiscat.csv',index=False,mode='x')
    print(e[e.residual==0][['linked','possible']].sum())
if __name__=='__main__':run()

"""Matched errors in km and paired bootstrap intervals by object or launch."""
import numpy as np,json,csv


def main():
    old={(int(r['year']),r['id'],int(r['h'])):r for r in csv.DictReader(open('results/dynamic-v1/validation.csv')) if r['year']!='original'}
    for f in ['scores','replay']:
     rows=json.load(open('results/xyz-v1/audit-full/'+f+'.json'))
     if f=='scores':
      for r in rows:
       t=old[r['year'],str(r['id']),r['h']]
       assert abs(float(t['sgp4'])-r['sgp4'])<1e-6
       r.update(dynamic=float(t['full']),early=float(t['early']))
     for h in (7,30):
      s=[r for r in rows if r['h']==h]
      print(f,h,len(s),'median mean p90 failures wins_vs_sgp4 wins_by_direct_against_row')
      def v(m):return np.array([r[m] for r in s])
      a,b=v('direct'),v('sgp4')
      for m in 'early dynamic baseline prior_xyz pilot phase unified speed density direct deployed sgp4'.split():
       if m in s[0]:
        e=v(m)
        print(m,np.round([np.median(e),e.mean(),np.quantile(e,.9),sum(e==20000),sum(e<b),sum(e>a)],3))
      for mask in [v('per')<445,(v('per')>=445)&(v('per')<700),v('per')>=700,v('year')==2022,v('year')==2024]:
       if mask.any():print(mask.sum(),*[round(np.median(v(m)[mask]),2) for m in ('direct','pilot','unified','sgp4')])
      if f=='scores':print('along',np.median(abs(v('along'))/a), 'top5',np.sort(a)[-5:].sum()/a.sum())
      ids=v('id' if f=='scores' else 'cloud')
      groups=[np.flatnonzero(ids==i) for i in np.unique(ids)]
      for m in ['sgp4','baseline' if f=='scores' else 'pilot']:
       c=v(m)
       out=[]
       for js in np.random.default_rng(7).integers(len(groups),size=(2000,len(groups))):
        i=np.concatenate([groups[j] for j in js])
        out.append([np.median(a[i])-np.median(c[i]),(a[i]-c[i]).mean()])
       print('95% rows lower/upper, columns direct minus comparator median and mean',m,np.quantile(out,[.025,.975],axis=0).round(2))


if __name__=="__main__":
    main()

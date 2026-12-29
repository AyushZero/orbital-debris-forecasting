"""Fixed-cost precision and overhead diagnostic, separate from the primary evidence."""
import argparse
from pathlib import Path
from time import perf_counter
import json
import numpy as np
from research.encounter import analyze as direct
from research.window_risk import analyze
from research.window_benchmark import cases


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    data=cases()
    analyze(data['encounter'],16,210)
    summary={}
    for i,(name,case) in enumerate(data.items()):
        rows=[]
        for k in range(16):
            seed=10000+100*i+k
            methods=[direct,analyze] if k%2 else [analyze,direct]
            results={}
            for method in methods:
                start=perf_counter()
                value=method(case,32768,seed)
                results[method]=value,perf_counter()-start
            baseline,t0=results[direct]
            y,t1=results[analyze]
            if baseline['finite_window']['hits']!=y['direct_hits']:
                raise ArithmeticError('Mismatched sampling')
            ratio=np.ptp(y['direct_interval'])/np.ptp(y['corrected_interval'])
            rows.append(dict(seed=seed,direct_s=t0,paired_s=t1,width_ratio=ratio,
                             **{key:y[key] for key in ('direct_hits','direct','corrected_raw',
                                'direct_interval','corrected_interval','actual_only','linear_only')}))
        (out/(name+'.json')).write_text(json.dumps(rows,indent=2,allow_nan=False))
        def vec(key):
            return np.array([r[key] for r in rows])
        w=vec('width_ratio')
        summary[name]=dict(median_width_ratio=float(np.median(w)),minimum_width_ratio=float(w.min()),
            narrower=int((w>1).sum()),zero_direct=int((vec('direct_hits')==0).sum()),
            direct_sd=float(vec('direct').std(ddof=1)),paired_sd=float(vec('corrected_raw').std(ddof=1)),
            direct_ms=float(1000*np.median(vec('direct_s'))),paired_ms=float(1000*np.median(vec('paired_s'))),
            discordances=int((vec('actual_only')+vec('linear_only')).sum()))
        print(name,summary[name],flush=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)

"""What portion of forecast population error survives every unknown decay status?

Only R4 aggregate development counts. The population is the initial eligible
catalogue cohort. A model exit is its 100 km cutoff, not observed reentry.
"""
import argparse
import csv
from pathlib import Path


def bounds(n, earlier, later, censored, crossed, hits, false_exit):
    unknown_exit = crossed-hits-false_exit
    if (n<=0 or n!=earlier+later+censored or not 0<=hits<=earlier
            or not 0<=false_exit<=later or not 0<=unknown_exit<=censored):
        raise ValueError('Inconsistent population accounting')
    # Extremes are sharp with no additional assumptions about the censored IDs.
    known_wrong = earlier-hits+false_exit
    low, high = earlier-crossed,earlier+censored-crossed
    return dict(predicted_remaining=n-crossed,remaining_min=later,remaining_max=later+censored,
                surplus_min=low,surplus_max=high,min_abs_count_error=max(0,low,-high),
                max_abs_count_error=max(abs(low),abs(high)),wrong_min=known_wrong,
                wrong_max=known_wrong+censored,
                guaranteed_surplus_fraction=max(0,low)/n,
                guaranteed_deficit_fraction=max(0,-high)/n)


def run(out):
    with Path('results/r4-v1/survival.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['band']=='-1']
    keys=('n','earlier','later','censored','crossed','hits','false_exit')
    seen=set()
    for row in rows:
        key=tuple(row[k] for k in ('panel','cloud','h','model'))
        if key in seen:
            raise ValueError('Duplicate population')
        seen.add(key)
        row.update(bounds(**{k:int(row[k]) for k in keys}))
    if len(seen)!=2*4*3*4:
        raise ValueError('Unexpected R4 coverage')
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)

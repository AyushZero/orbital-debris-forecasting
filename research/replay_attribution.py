"""Recompute the paired comparison without local archives or a validation reader."""
from pathlib import Path
import pandas as pd
from research.attribution import event
from research.attribution_audit import describe, interval

ROOT = Path(__file__).resolve().parents[1] / 'examples' / 'research_r'


def main():
    data = pd.read_csv(ROOT / 'errors.csv')
    data['family'] = data.cloud.map(event)
    summary, groups = [], []
    for (panel, h), g in data.groupby(['panel', 'h']):
        low, high = interval(g)
        row = dict(panel=panel, h=h, **describe(g), low=low, high=high)
        for by in ('cloud', 'family'):
            for key, sub in g.groupby(by):
                groups.append(dict(panel=panel, h=h, by=by, key=key, **describe(sub)))
            m = g.groupby(by)[['shared', 'regression']].median()
            row[by + '_delta'] = (m.shared - m.regression).mean()
        summary.append(row)
    for name, rows in [('summary', summary), ('groups', groups)]:
        ref = pd.read_csv(ROOT / f'attribution_{name}.csv')
        pd.testing.assert_frame_equal(pd.DataFrame(rows), ref, rtol=1e-10, atol=1e-9)
    print(pd.DataFrame(summary)[['panel','h','n','shared','regression','sgp4','low','high']])
    print(f'Verified {len(data)} paired errors and {len(groups)} subgroup summaries.')


if __name__ == '__main__':
    main()

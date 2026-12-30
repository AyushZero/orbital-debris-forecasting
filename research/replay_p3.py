"""Recompute Odyssey's development comparisons from aggregate probe counts."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.p1_score import MODELS, conditional_rank, gate, probes, summary

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'examples/p3'


def replay():
    evidence = json.loads((ROOT / 'orbital_lab/evidence.json').read_text(encoding='utf8'))
    counts = pd.read_csv(DATA / 'counts.csv.gz', float_precision='round_trip')
    altitude = probes()[:, 0]
    rows = []
    keys = ['family', 'h', 'width', 'panel', 'radius']
    for cell, d in counts.groupby(keys):
        d = d.sort_values('probe')
        np.testing.assert_array_equal(d.probe, np.arange(len(altitude)))
        y = d.truth.to_numpy()
        for name in evidence['mae']:
            x = d[name].to_numpy()
            rows.append(dict(zip(keys, cell), name=name, within=conditional_rank(x, y, altitude),
                             **summary(x, y)))
    scores = pd.DataFrame(rows)
    pairs = [('shared_mixed', m+'_mixed') for m in MODELS[:-1]]
    pairs.extend((m+'_mixed', m+'_fixed') for m in MODELS)
    result = pd.DataFrame([gate(scores, a, b) for a, b in pairs])
    pd.testing.assert_frame_equal(result, pd.read_csv(DATA / 'gates.csv'), atol=1e-12, rtol=1e-12)
    means = scores.query('width == 0.25').groupby('name').mae.mean()
    pd.testing.assert_series_equal(means, pd.Series(evidence['mae']).sort_index(),
                                   check_names=False, atol=1e-12, rtol=1e-12)
    early = pd.read_csv(DATA / 'breakup.csv').query("seed == 41 and model == 'transfer' and run == 0")
    expected = early.family.map(evidence['transfer'])
    if set(early.family) != set(evidence['transfer']) or len(early) != 4:
        raise ValueError('Missing breakup comparison')
    np.testing.assert_allclose(early.scale, expected, rtol=1e-12)
    return result


if __name__ == '__main__':
    print(replay().to_string(index=False))

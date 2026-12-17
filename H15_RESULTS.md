# H15 | Independent launch-group validation of adaptive feedback

The original feedback rule reduced the mean absolute group coverage gap from 5.12 to 3.14 percentage points and reduced the number of windows below 80% coverage from 13 to 8. The new miss-size rule brought mean coverage closer to 90% and lowered loss further. It left the same eight windows below 80%.

![H15 coverage across launch groups and windows](results/h15-v1/coverage.png)

The figure annotates coverage below 80%. Crosses mark windows with fewer than ten matches. Gray marks a window with zero matches.

## Test design

Ten of twelve unused launch associations passed the timing screen. USA 40 and Meteor 2-5 lacked sufficient matched IDs. We locked both methods before scoring and kept all eligible groups. Model weights were fitted on H13 groups. The new groups supplied 4,714 matches for local 2024 calibration and 4,193 scored 2025 matches from 702 IDs. The unchanged H14 feedback uses only past windows whose last matched target clears a five-day embargo. The added method starts with a pooled prior-year adjustment and uses the size of errors from up to two mature windows, with a minimum of 20 matches. The first few windows may receive little or no feedback after an abrupt change. See the [protocol](H15_PROTOCOL.md) and [cohort inventory](results/h15-v1/inventory.csv).

## 2025 performance

Means give equal weight to each launch. The coverage gap is the mean absolute group deviation from 90%. Worst-window coverage is the mean of the individual group minima. The radius column averages group medians. Misses contribute their excess beyond the radius to mean excess. Covered rows contribute zero.

| Method | Coverage | Gap (pp) | Worst-window average | Windows below 80% | Quantile loss (km) | Radius (km) | Mean excess (km) |
|---|---:|---:|---:|---:|---:|---:|---:|
| H12 group scaling | 88.76% | 4.74 | 71.09% | 12/79 | 212.62 | 802 | 163.95 |
| H14 B-star model | 87.36% | 5.12 | 69.55% | 13/79 | 158.59 | 502 | 120.06 |
| H14 original feedback | 89.55% | 3.14 | 72.36% | 8/79 | 156.99 | 521 | 112.70 |
| H15 miss-size feedback | 89.89% | 3.10 | 72.80% | 8/79 | 155.20 | 541 | 108.03 |

The original rule still improves gap and loss against both baselines after omitting any one launch. Its average minimum narrowly trails H12 group scaling when restricted to windows with ten or more matches, 72.36% versus 72.42%. The new rule has lower loss than original feedback under every single-launch omission, but its small gap advantage changes direction depending on the omitted launch. See [per-group results](results/h15-v1/summary.csv), [individual windows](results/h15-v1/windows.csv) and [launch omission checks](results/h15-v1/leave_one_launch_out.csv).

Four of the eight remaining low-coverage windows occur on day 120. Nimbus 2 covered 13 of 39 matches with original feedback and 14 of 39 with miss-size feedback. The synchronized failures motivate testing a shared time-varying predictor, but the day alignment alone cannot identify a cause. Five baseline failures on day 200 moved above or to 80% with each feedback rule. A launch's past coverage can lag an abrupt change in discrepancy. Coverage in the weakest windows remains far below target.

In 2025 there were also 6,624 absent, 1,114 stale, 99 short-history and 706 missing-target cases across eligible groups. The results apply to matched catalogue discrepancies, assume immediate catalogue availability and condition on a timing screen covering both years. The launch groups are independent of the groups used for development, with shared test dates and possible common space-weather effects. Local 2024 calibration is required. Independent tracking would be needed to measure physical position uncertainty. See [availability counts](results/h15-v1/availability.csv).

## Reproduction

Run in order from the repository root. Stop on errors. Extraction and scoring reuse verified receipts. The report replays all 8,907 raw SGP4 discrepancies to within 2e-12 km. The existing archives suffice for H15. See the [freeze record](results/h15-v1/freeze.json) and [replay results](results/h15-v1/replay.csv).

~~~powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h15 prepare
python -m research.h15 2024
python -m research.h15_model
python -m research.h15 2025
python -m research.h15_report
python -m research.h15_plot
python -m pytest -q tests
python -m research.verify_area2
~~~

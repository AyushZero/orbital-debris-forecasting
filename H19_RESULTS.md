# H19 | Coverage reliability of the combined ML radius

A lower bound of 85% of the fixed-control radius reduced severe undercoverage and retained a smaller loss advantage. Chronological scaling had mixed results and failed on the additional schedules. The lower bound was chosen for further testing after this retrospective comparison.

![Loss and coverage trade-off](results/h19-v1/coverage-tradeoff.png)

## Chronological comparison

We froze three methods that use up to two fully matured windows from the same schedule. The signed rule uses pooled and group-specific 90th percentile error-to-radius ratios. The fallback rule moves halfway toward the fixed radius when recent unadjusted blend coverage is below 85% and the fixed method covered more. The combined rule applies both. The five-day embargo was checked against the earliest matched origin for each cutoff. See the [protocol](H19_PROTOCOL.md) and [timing ledger](results/h19-v1/30/ledger.csv).

Two additional 2025 schedules start on days 30 and 40. They include 4,162 matched comparisons across nine previously studied launches and 144 launch windows. Their SGP4 discrepancies replayed within 2e-12 km. Four earlier schedules provide another 8,629 matched rows across 288 launch windows. Intervals and objects overlap. Summaries weight groups and schedules equally, while low-window totals count occurrences. Metrics apply to matches. See [replay](results/h19-v1/replay.csv) and [scores](results/h19-v1/macro.csv).

On the additional schedules, signed scaling raised the blend's mean group gap from 4.06 to 4.40 percentage points and increased loss from 118.98 to 127.30 km. The fixed control scored 125.28 km. The fallback retained lower loss but raised the gap to 4.13 points. On earlier schedules the signed rule reduced the gap to 3.71 points, while windows below 80% increased from 49 to 51. No chronological option met all criteria across the schedule sets.

## Forecast-time lower bound

After reviewing the chronological results we evaluated three fixed rules. The lower bound uses the larger of the blend radius and 85% of the fixed radius. The two-sided rule also caps at 115% of fixed. Pooling uses a geometric mean with 25% weight on fixed. All three depend only on the two forecast radii. We chose the lower bound for a later-year companion comparison because it reduced low-coverage windows in both sets.

| Schedule and method | Loss (km) | Coverage | Gap (pp) | Mean worst window | Windows below 80% |
|---|---:|---:|---:|---:|---:|
| Additional fixed | 125.28 | 88.60% | 3.76 | 65.42% | 29/144 |
| Additional blend | 118.98 | 87.99% | 4.06 | 61.01% | 28/144 |
| Additional lower bound | 121.42 | 88.51% | 3.77 | 62.89% | 26/144 |
| Earlier fixed | 126.10 | 88.77% | 4.01 | 68.24% | 48/288 |
| Earlier blend | 116.05 | 88.81% | 4.50 | 65.26% | 49/288 |
| Earlier lower bound | 118.11 | 89.46% | 4.07 | 67.38% | 47/288 |

The lower bound retained 3.1% and 6.3% lower loss than fixed on the additional and earlier schedules. This retained approximately 61% and 80% of the unadjusted blend's loss reduction, respectively. On the additional schedules, the average median radius rose from 710 to 757 km. It remained below the fixed control's 783 km. The absolute calibration gap was essentially level with the fixed control there. The worst-window average remained below fixed in both sets.

Omitting the same window position from each additional schedule preserved lower loss versus fixed in all eight comparisons. The gap improved versus the blend in seven of eight. Results varied by schedule. On the day-50 schedule, where original average coverage was already 94.10%, the lower bound increased the gap from 4.20 to 4.34 points. The 2025 data informed the choice. See [guard comparisons](results/h19-v1/guard/macro.csv), [window metrics](results/h19-v1/guard/windows.csv) and [omission sensitivity](results/h19-v1/guard/sensitivity.csv).

## Reproduction

Run from the project root using PYTHONPATH=.deps, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1 and MPLBACKEND=Agg.

~~~powershell
python -m research.h19
python -m research.h19_guard
python -m research.h19_transfer rehearse
python -m pytest -q tests
~~~

The rehearsal reproduced all 4,162 floor radii from the additional schedules. After H17 and H18 transfer have run on verified 2026 records, run python -m research.h19_transfer run. The companion comparison was frozen before those records became available. The 2026 result is pending.

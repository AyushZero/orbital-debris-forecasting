# H16 | The day 120 coverage drop and shared uncertainty adjustments

![Archive counts and shifted-date coverage](results/h16-v1/h16.png)

## What happened on day 120

Day 120 is the May 1, 2025 UTC cutoff, counting January 1 as zero. For the H15 groups with coverage below 80% at that cutoff, the latest usable catalogue epoch was typically more than two days old. The forecast horizon still ran 29 to 31 days from each actual epoch.

| Four affected H15 groups pooled | Day 80 | Day 120 | Day 160 |
|---|---:|---:|---:|
| Matched rows | 253 | 244 | 278 |
| Median age at cutoff, days | 0.21 | 2.23 | 0.36 |
| Median discrepancy, km | 102 | 229 | 36 |
| Median feedback radius, km | 435 | 193 | 142 |
| Coverage | 89.7% | 56.6% | 96.8% |

The H15 cohort had 746 retained epochs on April 27, 79 on April 29 and 58 on April 30. H13 and H14 show the same thinning. This establishes reduced sampling in the archives examined. The cause of the gap is unknown. The other six H15 groups had a similarly old median epoch of 2.21 days and still covered 89.5% of matches. Replacing the age input alone with 0.3 days while fixing each TLE, error and feedback factor left coverage unchanged or slightly worse. See [archive counts](results/h16-v1/archive_counts.csv) and [input sensitivity](results/h16-v1/age.csv).

Among the 210 objects matched at all three cutoffs, each affected group had larger median errors and lower coverage on day 120 than on either adjacent date. Across all 244 affected day-120 matches, 92.6% of along-track residuals were negative using the later fit minus the SGP4 prediction projected on the predicted transverse direction. Mean F10.7 declined from 162.7 over days 110–116 to 132.7 over days 120–146. The shared error direction is consistent with a common change in motion or catalogue fitting. These retrospective observations cannot isolate a physical cause. The affected groups were chosen for their low coverage. See [paired objects](results/h16-v1/paired.csv) and [weather and error diagnostics](results/h16-v1/diagnosis.csv).

## Held-out launch groups and shifted dates

We excluded all previously screened launch groups and object IDs. Nine of twelve candidates passed the timing screen. Cosmos 2491, SL-12 and CZ-3C 2012 fell below the ID threshold. The test used 2,265 local calibration matches from 2024 and 2,246 matches from 362 objects on eight shifted 2025 dates. Availability also included 4,008 absent, 446 stale, 51 short-history and 345 missing-target cases. These are new cutoff dates within the same year. Thirty-day intervals partly overlap previous experiments. See the [fixed protocol](H16_PROTOCOL.md), [inventory](results/h16-v1/inventory.csv) and [availability](results/h16-v1/availability.csv).

At each cutoff we applied a common multiplier to the original H14 feedback radius. The solar component responds to a decline in the latest seven completed days of F10.7 relative to the preceding 21 days. The second component responds to low median group coverage in the last fully matured window. Each can add up to 15%. The combined rule multiplies them. We checked the weather cutoff and five-day label embargo against the earliest origin in each group. The [adjustment ledger](results/h16-v1/adjustments.csv) records the information used.

| Method | Mean coverage | Mean absolute gap, pp | Mean minimum | Loss, km | Mean group median radius, km |
|---|---:|---:|---:|---:|---:|
| H12 group | 84.87% | 5.99 | 55.46% | 174.54 | 719 |
| B-star model | 83.96% | 6.45 | 48.52% | 118.47 | 628 |
| Original feedback | 85.40% | 5.00 | 49.38% | 121.79 | 667 |
| H15 miss-size feedback | 85.87% | 4.90 | 49.92% | 121.03 | 680 |
| Original plus solar | 87.83% | 3.31 | 59.89% | 116.80 | 713 |
| Original plus group feedback | 85.95% | 4.73 | 49.38% | 125.03 | 685 |
| Combined | 88.17% | 3.15 | 59.89% | 120.45 | 722 |

Launches have equal weight. The combined rule reduced mean excess beyond the radius from 57.34 to 44.21 km and reduced windows below 80% from 16 to 14 of 72. Eight of the remaining failures occurred on day 260. The weakest window covered 12 of 24 matches for SL-14 (1987). The solar component alone achieved the lowest loss and the same average minimum as the combined rule. See [full metrics](results/h16-v1/macro.csv) and [window scores](results/h16-v1/windows.csv).

The combined rule improved gap and loss over original feedback after each single-launch omission. Omitting day 260 reversed both comparisons. The combined gap then reached 3.63 points against 2.83 for original feedback, with losses of 106.46 and 101.04 km. These checks omit observations from scoring while retaining the issued forecasts. See [date sensitivity](results/h16-v1/leave_one_date_out.csv) and [launch sensitivity](results/h16-v1/leave_one_launch_out.csv).

An exploratory constant multiplier equal to the geometric mean of all eight combined factors gave a 3.52-point gap. Two of seven circular shifts beat the aligned factors on both gap and loss. The shifted and constant controls use hindsight and serve only as diagnostics. Evidence that the timing itself generalizes remains limited. A later-year test needs a 2026 TLE archive spanning January through at least December 1. See [timing sensitivity](results/h16-v1/sensitivity.csv).

## Reproduction in PowerShell

Run from the project root with existing H13–H15 outputs. Stop at any failed command. Verified year and group receipts allow reruns. The [replay](results/h16-v1/replay.csv) checked 4,511 discrepancies to within 2e-12 km.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h16_diagnose
python -m research.h16_gap
python -m research.h16_age
python -m research.h16 prepare
python -m research.h16 2024
python -m research.h16_model
python -m research.h16 2025
python -m research.h16_report
python -m research.h16_timing
python -m research.h16_plot
python -m pytest -q tests
python -m research.verify_area2
~~~

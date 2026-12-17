# H22 | Can orbital history flag failures in 30-day uncertainty estimates?

**Retain the standalone quantile learner, its simpler control and the prespecified guard for later-year testing.** The guard improved mean worst-window coverage and reduced loss on both shifted cohorts. The standalone learner reduced loss further. The simple model often covered more cases at the cost of wider radii. The 90% coverage target remains imperfect.

These are radii for discrepancies between SGP4 and later catalogue elements. No independent truth trajectory is available. Neither collision risk nor improved SGP4 point accuracy follows from these results.

## Investigating the two failures

[Matched cases](results/h22-v1/windows.csv) and [missingness](results/h22-v1/availability.csv) cover all 56 H21 cutoffs. Day 0 in the diagnostic tables pools the other 54 cutoffs. Below, feature medians weight matched pairs. Historical error medians exclude unavailable propagations.

| 2025 offset | Matched | Origin age, days | Signed B-star revision | 7-day error, km | 30-day error, km |
|---|---:|---:|---:|---:|---:|
| Other cutoffs | 24,512 | 0.397 | 0.000 | 6.10 | 134.20 |
| 122 | 477 | 0.240 | −0.013 | 4.43 | 136.74 |
| 317 | 470 | 0.543 | +0.614 | 9.58 | 99.07 |

Revision is current B-star minus its 14-day median, divided by the absolute median plus median absolute deviation plus 1e-7. The [28-day comparison](results/h22-v1/history-summary.csv) also showed a large increase on 317. Both recent and longer comparisons were quiet on 122. Fresher observations did not prevent that failure. Neither stale elements nor a large historical error alone explains both dates. The exact cause of day 122 remains unresolved.

For each fragment, previous elements near 7 and 30 days before origin are propagated to the origin. We perturb the older B-star by 1% of the 28-day scale and project the position residual onto the change in propagated position. This estimates how far the current B-star lies from the locally inferred value, in scale units. It is a noisy linear approximation subject to orbit fit errors and other forces. It does not measure physical area-to-mass ratio. Missing or near-zero sensitivity yields a missing feature. No future weather enters the new learner. The catalogue provides element epochs, so actual publication latency remains unverified.

## Development results

Coverage is averaged equally across the 17 groups. H21 used these dates for development. The extra shock adjustment is exploratory and its effect should be checked prospectively.

| Method | Day 122 | Day 317 | Titan 65 on 317 |
|---|---:|---:|---:|
| H21 bounded | 64.22% | 52.60% | 0/30 |
| H22 guard | 79.96% | 64.50% | 1/30 |
| Standalone learner | 85.79% | 76.86% | 10/30 |
| Standalone plus shock | 85.79% | 90.32% | 24/30 |
| Simple standalone | 95.16% | 86.69% | 25/30 |

On 122, the standalone learner covered 20/31 Titan 65 and 8/8 Meteor 8 cases, up from 5/31 and 1/8. On 317, even the reinforced learner's worst group reached only 63.64%. See [all group rates and losses](results/h22-v1/failures.csv).

## Shifted evaluation

The [primary protocol](H22_PROTOCOL.md) used 28,450 matched 2024 comparisons from 59 cutoffs, including the same launches as evaluation. Training ends before all 2025 origins. The [secondary comparison](H22_DIRECT.md) was specified after development and before reading shifted metrics. H16 contributed 8,481 and H20 contributed 5,981 matches at four starts and eight cutoffs per start. Dates shift by only a few days. Objects, forecast periods and weather overlap, so these are sensitivity checks. Counts cannot be treated as independent sample sizes.

For each group and schedule we compute coverage, 90th-quantile pinball loss in km, median radius and the minimum of the eight window coverages. Each group and schedule receives equal weight. Lower loss is better. Overall coverage should be near 90%.

| Cohort | Model | Coverage | Mean minimum | Loss, km | Mean median radius, km |
|---|---|---:|---:|---:|---:|
| H16 | Fixed | 87.22% | 64.52% | 134.59 | 790 |
| H16 | H21 bounded | 90.23% | 70.94% | 127.75 | 869 |
| H16 | H22 guard | 94.68% | 80.03% | 118.29 | 973 |
| H16 | Standalone | 95.02% | 81.79% | 100.20 | 920 |
| H16 | Standalone plus shock | 95.70% | 82.91% | 102.11 | 944 |
| H16 | Simple standalone | 96.92% | 88.87% | 111.07 | 1,112 |
| H20 | Fixed | 86.84% | 61.37% | 144.24 | 717 |
| H20 | H21 bounded | 90.17% | 66.77% | 128.39 | 797 |
| H20 | H22 guard | 94.45% | 78.50% | 117.88 | 884 |
| H20 | Standalone | 93.65% | 77.85% | 93.23 | 696 |
| H20 | Standalone plus shock | 94.33% | 79.09% | 97.28 | 721 |
| H20 | Simple standalone | 95.36% | 87.58% | 100.69 | 797 |

![Failure dates and shifted comparisons](results/h22-v1/comparison.png)

The primary guard reduced windows below 80% from 40 to 17 of 288 and from 41 to 21 of 256. Both objectives survived [omitting each start or launch](results/h22-v1/scores-shifted/omissions.csv) and excluding offsets within 10 days of either failure. The single worst shifted windows reached only 40.00% and 39.29%. After day 280 guard coverage exceeded 98% in both cohorts and loss exceeded H21 bounded by 8.93 and 4.13 km. Extra protection is expensive in quiet periods.

### What made a difference?

The [direct controls](results/h22-v1/direct/scores-shifted/macro.csv) compare refitted trees with identical settings. Losses below are H16 and H20 in that order.

- Using 3,861 labels at eight training cutoffs instead of 28,450 raised loss to 116.99 and 105.26 km. This comparison changes sample size and dates together. The 3,861 overlapping labels matched prior scores within 2e-12 km.
- Removing revision features raised loss to 102.17 and 95.41 km. Removing propagation features raised it to 102.98 and 94.46 km. These feature families share information because the propagation calculation uses B-star.
- Omitting age produced 99.94 and 93.64 km. Its incremental value is inconclusive.
- Simple standalone retains geometry and current B-star. It gave the best mean minima among the displayed methods. Direct plus shock improved minima compared with standalone but raised loss. None establishes reliable coverage on every date.
- The [primary comparison](results/h22-v1/scores-shifted/macro.csv) retains the H21 baseline, which already uses several related inputs. The guard never shrinks H21. The standalone model can shrink radii and does not impose the H21 floor. See the separate floor95 control for that constraint.

## Reproduce and resume

From the project root in PowerShell, use the existing local inputs and dependencies. Complete receipts are checked on restart. The original H21 group writers label some H22 log lines H17e, H18 or H21c. All new outputs live under results/h22-v1.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
function Invoke-H22Module {
    python -m @args
    if ($LASTEXITCODE -ne 0) { throw "Failed module $args" }
}
Invoke-H22Module research.h22_audit
Invoke-H22Module research.h22_history
foreach ($part in 'freeze','train','H20','H16') { Invoke-H22Module research.h22 $part }
Invoke-H22Module research.h22_report development
Invoke-H22Module research.h22_direct freeze
Invoke-H22Module research.h22_report shifted
foreach ($part in 'development','shifted') { Invoke-H22Module research.h22_direct $part }
Invoke-H22Module research.h22_transfer rehearse
Invoke-H22Module research.h22_summary
Invoke-H22Module pytest -q tests
```

The authoritative [transfer receipt](results/h22-v1/transfer-v2/inputs.json) covers both rehearsals. The earlier transfer directory is archival. Once the 2026 archive is available complete H17–H21 first, then run `python -m research.h22_transfer run` and inspect availability and scores. Next run `python -m research.h22_transfer supplement`. The supplement uses only the nine H16 groups and direct models at starts 37 and 42, covering offsets 317 and 122. It requires later TLE targets through approximately offset 353. No additional weather file is needed. The same calendar offset need not reproduce a 2025 disturbance. No 2026 performance has been measured.

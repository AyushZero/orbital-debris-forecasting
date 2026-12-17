# H24 | Historical propagation errors for eccentric debris

**The eccentric-orbit specialist lowered 90th-quantile loss on all six launches in the main 2025 test.** Compared with H23's broad tree, mean loss fell 32.2%, from 251.54 to 170.48 km. Coverage rose from 88.03% to 91.14%, but the mean radius increased 18.3%. Paired resampling supports the loss reduction more consistently than the coverage improvement. The Meteor 8 failure is a separate, nearly circular case.

## Meteor 8, offset 238

The [timing audit](results/h24-v1/status.csv) found five evaluable fragments among 52 listed members. Twelve lacked records, 15 had stale elements, two lacked sufficient recent history and 18 lacked a target within the 30 ± 1 day matching window. None of the four H23 sensitivity variants covered the five matched targets. There is no measured error for the other 47 members.

- All five later catalogue positions lay ahead of the SGP4 prediction along the predicted direction of motion. Along-track displacement accounted for a median 99.79% of the error magnitude. The [individual residuals](results/h24-v1/meteor.csv) were 1.11–1.58 times H23's full radius. The median discrepancy was 922 km versus 572 km on 56 previous study comparisons for the same IDs.
- Only two had an eligible seven-day hindcast. All five had a 30-day hindcast, but the median error of 266 km was smaller than the same objects' comparison median of 457 km. Median observation age was 1.20 versus 0.88 days. The five cases cannot establish an age effect.
- Substituting the previous 14-day B-star median improved one forecast. Zero B-star improved none. Among 432 matches in the other 16 H16/H20 launches at the same cutoff, 89.58% also had positive along-track residuals. See the [direction and B-star comparisons](results/h24-v1/direction.csv).
- Mean solar flux was 123.7 over offsets −10 to −4 relative to cutoff, 176.2 over the excluded three days and 228.8 during the next week. The common displacement is consistent with a shared disturbance, but the observations cannot distinguish atmospheric effects from catalogue fitting and sampling. [Retrospective weather](results/h24-v1/weather.csv) never enters the H24 learner.

The cause remains unresolved. Median eccentricity was 0.0018. The new specialist therefore does not change these five forecasts.

## What changed for eccentric groups?

The [support audit](results/h24-v1/support.csv) found zero B-star for every matched Centaur and Centaur 14 case. Relying on B-star changes alone leaves these groups little information. We trained on the six H12–H15 groups with all evaluated eccentricities above 0.1. Four isolated objects in two mixed H16/H20 groups remain outside the specialist study. Each evaluated cohort was excluded from both fitting and calibration, including both H12 groups when evaluating H12.

The model adds summaries of 7-, 14- and 30-day propagation errors ending no later than the forecast origin. Earlier element sets are also projected to exactly 30 days after origin to measure disagreement. The forecast clock uses no future TLE. The outcome remains the distance to a later catalogue reference. This work evaluates uncertainty around SGP4, without establishing true position error, collision probability or a physical area-to-mass estimate.

[H24 protocol](H24_PROTOCOL.md) fixed the primary analysis before scoring. Across 2024 there were 10,398 eligible matches at 59 offsets. Each outer fit used 5,362–9,316 of these. For scale estimation, a second cohort was withheld in turn. Inner training used offsets through 225 and validation used 265–325 with at least five days between latest label and earliest validation origin. The multiplier was the launch-balanced 90th percentile of error divided by radius, clipped to 0.75–1.5. Source-only factors ranged from 1.122 to 1.322. This is empirical calibration with no guaranteed coverage under distribution shift.

## Paired 2025 results

Primary starts 24, 34, 44 and 49 yielded 4,379 matches in 192 group windows. Each schedule covers eight dates. Metrics average equally over launches and schedules. Mean minimum is the average of each launch-schedule's lowest window coverage. Loss is 90th-quantile pinball loss in km. Lower loss is better. Compare [all scores](results/h24-v1/scores/macro.csv) and [individual launches](results/h24-v1/groups.csv).

| Method | Coverage | Mean minimum | Mean radius, km | Loss, km | Windows below 80% |
|---|---:|---:|---:|---:|---:|
| H23 original | 80.00% | 59.95% | 1,218 | 312.56 | 85 |
| H23 broad | 88.03% | 70.38% | 1,514 | 251.54 | 41 |
| Dense plain specialist | 88.65% | 69.70% | 1,479 | 197.01 | 36 |
| Historical features only | 86.75% | 64.18% | 1,578 | 182.24 | 48 |
| Enhanced, unscaled | 86.79% | 65.27% | 1,449 | 176.23 | 48 |
| Enhanced, calibrated | 91.14% | 73.48% | 1,791 | 170.48 | 22 |
| Geometric blend with H23 broad | 90.96% | 72.89% | 1,560 | 193.64 | 24 |

The blend is a useful alternative when radius is constrained. It took only 3.0% more mean radius than H23 broad. The calibrated learner gave the lowest aggregate loss here. Its mean coverage was 91.18% on 2,248 additional shifted cases and 90.35% on 2,282 diagnostic cases. These observations overlap in time and object identity.

**Important exceptions.** H12 coverage improved from 81.71% to 88.16%, below target. AMC 14 reached 85.92%. Centaur 14's mean minimum declined from 54.3% to 48.0%, with only one of four cases covered at offset 244. CZ-3C's mean minimum declined from 83.9% to 75.9%. The worst single primary window across all six dropped from 43.33% to 25.00%.

Across all 28 H12–H15 launches, a secondary calculation applied the calibrated model only to these six and retained H23 broad elsewhere. On 65,478 comparisons, loss changed from 107.38 to 90.01 km, coverage from 90.11% to 90.78%, and mean radius from 955.91 to 1,015.19 km. Windows below 80% decreased from 125 to 106 of 896. This [conditional comparison](results/h24-v1/policy.csv) reuses the same six groups and leaves 22 groups unchanged.

## Strength of evidence

We resampled the same observations for both methods in each of 10,000 paired draws with seed 2401. Launch resampling preserves each group's history. Time resampling draws eight aligned 40-day cycles or four adjacent 80-day blocks, keeping staggered starts and all launches together. Crossed draws resample launches and blocks independently. Pair counts are recomputed per schedule. For minima we use launch resampling alone because resampling dates can omit the most extreme date. Ranges are 2.5th–97.5th percentiles conditional on fitted models.

![Paired effects with 95% bootstrap ranges](results/h24-v1/intervals.png)

The first contrast compares the calibrated specialist with H23 broad. The other two compare enhanced and plain specialists after both receive the same calibration procedure. Negative loss changes favor the enhanced model.

| 2025 specialist minus H23 broad | Estimate | Launch range | Launch and 40-day range |
|---|---:|---:|---:|
| Loss, km | −81.07 | −133.05 to −37.38 | −152.74 to −28.32 |
| Coverage, percentage points | +3.11 | +0.23 to +6.16 | −0.16 to +6.55 |
| Mean radius, km | +276.65 | −42.39 to +672.18 | −56.14 to +709.25 |
| Mean minimum, percentage points | +3.10 | −3.42 to +9.58 | Not estimated |

With 80-day blocks the crossed loss range was −142.07 to −31.82 km. The mean loss reduction remained 57.63–98.56 km when omitting one cohort and 68.49–89.26 km when omitting one cycle. The conditional 28-launch change was −17.37 km with a crossed 40-day range of −39.19 to −2.86 km. Its coverage range included zero.

The same procedure applied to H23's broader average versus original on the 28 launches gave a loss change of −9.32 km (−15.97 to −3.86), coverage change of +0.64 points (−0.32 to +1.71) and radius change of −2.29 km (−29.69 to +29.52). Treat the small radius saving as uncertain.

[Six-launch intervals](results/h24-v1/statistics/eccentric/intervals.csv) · [Influence checks](results/h24-v1/statistics/eccentric/influence.csv) · [17-launch H23 intervals](results/h24-v1/statistics/folds/intervals.csv) · [28-launch H23 intervals](results/h24-v1/statistics/external/intervals.csv)

## Earlier-year check and fair calibration control

The [additional backtest](H24_BACKTEST.md) refitted on 12,955 matches from 2022 and scored 5,897 primary matches from 2023. Neither comparison uses a later fitted model to predict earlier outcomes. Both the plain and enhanced specialist were calibrated separately within their source years. The H23 broad comparison also changes sampling density and training composition, so it cannot attribute the entire gain to the extra features.

| Test year | Plain loss | Enhanced loss | Crossed 40-day range for change, km | Plain coverage | Enhanced coverage |
|---|---:|---:|---:|---:|---:|
| [2023](results/h24-v1/backtest/scores-2023/intervals.csv) | 340.14 | 291.57 | −95.79 to −14.70 | 88.19% | 88.82% |
| [2025](results/h24-v1/backtest/scores-2025/intervals.csv) | 191.75 | 170.48 | −59.96 to −0.24 | 91.74% | 91.14% |

The earlier-year calibrated model missed 90% coverage. Both paired coverage-change ranges span zero. Six launches in four cohorts, shared training histories, retrospective group selection, overlapping targets and exploratory comparisons limit generalization. The ranges omit model refitting uncertainty and multiple-comparison adjustment. They are not certification or prospective confidence guarantees.

## Reproduction and handoff

Use PowerShell in the project root with the local dependencies. Use the latest incomplete stage in TASKS.md to resume. Preserve receipts and raw archives.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
function Invoke-H24Module {
    python -m @args
    if ($LASTEXITCODE -ne 0) { throw "Failed module $args" }
}
Invoke-H24Module research.h24_audit
Invoke-H24Module research.h24_meteor
Invoke-H24Module research.h24_model freeze
Invoke-H24Module research.h24_data 2024
Invoke-H24Module research.h24_model train
Invoke-H24Module research.h24_data 2025
Invoke-H24Module research.h24_report
Invoke-H24Module research.h24_stats
Invoke-H24Module research.h24_archive freeze
Invoke-H24Module research.h24_archive 2022
Invoke-H24Module research.h24_zip
Invoke-H24Module research.h24_replication 2023
Invoke-H24Module research.h24_replication 2025
Invoke-H24Module research.h24_transfer rehearse
Invoke-H24Module research.h24_summary
Invoke-H24Module pytest -q tests
Invoke-H24Module research.verify_area2
```

The 2023 wrapper accepts the known text member and its AppleDouble metadata companion. The six-group [2026 rehearsal](results/h24-v1/transfer/inputs.json) reproduced all 4,379 historical forecasts. A full Space-Track annual archive covers both this and the previous H16 study. The old 406-ID subset alone is insufficient. If access is limited to selected objects, use the [additional 696 IDs](results/h24-v1/transfer/norad-ids.txt) and retain the export separately. After verifying complete annual input and the H17–H23 sequence, run `python -m research.h24_transfer run`. Targets extend through approximately offset 360, so an incomplete year may omit late observations. No 2026 result has been measured.

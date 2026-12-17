# H25 | How much uncertainty can we remove?

**Keep H24 as the reference and carry the exploratory pool into the later-year test.** The pool gave smaller mean radii and lower average pinball loss in all three historical years. Only 2025 met every criterion. The stricter budget delivered a larger reduction in radius but gave up coverage, particularly in 2023. These are uncertainty estimates around SGP4 catalogue discrepancies. We did not move the predicted position or demonstrate a reduction in position error.

## What happened to Centaur 14 and AMC 14?

The [timing audit](results/h25-v1/availability.csv) distinguishes eligible origins missing a target from absent, stale and insufficient histories. The [endpoint analysis](results/h25-v1/geometry.csv) is diagnostic only. All speeds below refer to SGP4 motion at the later comparison epoch. The learner never sees that epoch or its realized speed.

- **Centaur 14.** Of 108 listed objects at offset 244, 38 were absent, 50 were stale and six had short histories. Of the remaining 14, ten lacked a target at 30 ± 1 days. H24 covered one of four matched cases. For the whole 2025 primary panel, the 43 misses spanned 27 of 66 matched IDs. Misses had fewer recent updates than hits (median 7 versus 10), higher disagreement among prior-element forecasts (36.6 versus 12.6 km), and higher endpoint speed (4.68 versus 3.67 km/s). All matched B-star values were zero. The median earlier 30-day discrepancy was smaller among misses, so a large past error was not a reliable warning.
- **AMC 14.** At offset 194, 28 of 40 eligible origins had targets. H24 covered 18. Across the primary panel, 118 misses spanned 41 of 64 matched IDs. Median endpoint speed was 8.89 km/s for misses and 7.58 km/s for hits. Observation ages were similar (0.72 and 0.74 days), while the median earlier 30-day discrepancy was larger for misses (975 versus 786 km). Prior-element disagreement was lower for misses, the opposite of Centaur 14. The four most frequently missed objects contributed 34 of the 118 misses.
- The median absolute projection of the discrepancy onto the predicted velocity direction exceeded 99% of the total discrepancy among both groups' misses. This motivated testing historical speed as a scale proxy. It does not establish a clock, drag, or force-model cause. Catalogues may sample orbit phases unevenly.

### Missing-target sensitivity

The primary estimand conditions on a matched future catalogue record. Treating each unavailable eligible target as either a miss or a hit gives bounds of 7.14–78.57% for Centaur 14 at 244 and 45–75% for AMC 14 at 194 under H24. These bounds describe missing outcomes, not sampling confidence. Neither window could reach 90% even under its favorable bound.

Only for a sensitivity check, we expanded matching to 30 ± 2 days, kept the same origins, and verified every previously scored radius and label. This added 438 cases in 2025 and 406 in 2023 across the two groups. Added targets have a different horizon distribution. They do not resolve the remaining missingness.

| 2025 window | H24 original | Pool original | H24 expanded | Pool expanded |
|---|---:|---:|---:|---:|
| Centaur 14, offset 244 | 1/4 | 2/4 | 2/7 | 4/7 |
| AMC 14, offset 194 | 18/28 | 17/28 | 21/34 | 20/34 |

Across primary starts the pool raised Centaur 14 coverage from 93.35% to 94.74% and its mean minimum from 48.04% to 59.06%. AMC 14 coverage rose from 85.92% to 86.56%, while mean minimum was nearly unchanged (75.25% to 75.21%). The pool worsened the specific AMC 14 window above. In 2023, AMC 14 coverage dropped from 77.86% to 76.30% under the pool and remained only 76.54% after expanding matching. See the [2025 sensitivity](results/h25-v1/missing/2025/summary.csv), [2023 sensitivity](results/h25-v1/missing/2023/summary.csv) and [launch results](results/h25-v1/groups.csv).

## Frozen design and exploratory follow-up

The [protocol](H25_PROTOCOL.md) holds out a complete cohort for testing, including all its launches. For each source year, inner fits used offsets through 225, withheld another cohort and evaluated it on offsets 265–325. The last fitted label preceded the first validation origin by at least five days. Each model was then refitted on all allowed source rows. Each test year follows its own training year. The same six launches recur and adjacent runs share a year, so the results are reported separately.

The **source budget** is 95% of H24's mean radius on inner validation predictions, weighting each launch equally. A method-specific constant brings its source mean to that budget. All [52 budget checks](results/h25-v1/budgets.csv) passed. This is a historical size target, not a cap on a future object or guarantee of 90% coverage.

The new inputs summarize speeds at earlier catalogue updates, discrepancies divided by earlier forecast speed, and direction consistency at 7, 14 and 30 days. The phase tree adds these features to H24. A normalized tree also scales the target by a historical error estimate. The prespecified primary combination takes the geometric mean of H24's uncalibrated tree and the normalized tree, then applies the source budget. The original H24 blend combines calibrated H24 and H23 broad. Its budget control used historical broad-model refits excluding both outer and inner cohorts. That comparator is available only in 2025.

After inspecting 2025, we [froze an exploratory pool](H25_FOLLOWUP.md) before examining its earlier-year performance. It averages H24 and the phase candidate and adds one third of any positive excess of the primary combination, capped at a 10% increment. The raw pool has no extra scaling. A second version uses the same historical budget. The 2024 follow-up used the same rules without retuning. These comparisons are retrospective and the preceding H24 research had already inspected 2023 and 2025 outcomes.

## Results

The four primary starts have 32 cutoffs per launch. For each launch and schedule, calculate mean coverage, mean radius, mean 0.90 pinball loss and the minimum of eight window coverage rates. Average those values over launches and schedules equally. Lower loss is better. Mean minimum measures the typical worst window. The original aim required lower radius, no increase in loss, at least 90% coverage and no decline in mean minimum.

| Year and pairs | Method | Radius, km | Coverage | Mean minimum | Loss, km |
|---|---|---:|---:|---:|---:|
| 2023 · 5,897 | H24 | 1,813.8 | 88.82% | 71.41% | 291.57 |
| | Primary combination | 1,668.1 | 85.49% | 62.21% | 284.26 |
| | Exploratory pool | 1,797.1 | 88.45% | 70.55% | 284.12 |
| | Pool at budget | 1,715.1 | 87.56% | 68.35% | 290.29 |
| 2024 · 5,774 | H24 | 2,262.3 | 92.10% | 76.81% | 231.22 |
| | Primary combination | 2,128.8 | 90.87% | 72.45% | 224.25 |
| | Exploratory pool | 2,247.6 | 92.32% | 76.78% | 217.28 |
| | Pool at budget | 2,144.2 | 91.34% | 74.29% | 217.82 |
| 2025 · 4,379 | H24 | 1,791.1 | 91.14% | 73.48% | 170.48 |
| | Primary combination | 1,735.8 | 90.14% | 71.04% | 171.11 |
| | Exploratory pool | 1,763.8 | 91.87% | 75.27% | 167.36 |
| | Pool at budget | 1,683.3 | 90.94% | 73.27% | 166.75 |

![Changes from H24, with leftward values indicating a reduction](results/h25-v1/tradeoffs.png)

- The primary combination failed the full test each year. The 2025 phase tree alone cut radius 7.46% and loss 2.80 km but lowered mean minimum by 0.22 points and increased windows below 80% from 22 to 31.
- At the same 2025 source budget, a uniform 5% cut scored 170.19 km loss and 90.41% coverage. The rescaled H24 blend gave 193.39 km and 91.89%, versus 166.75 km and 90.94% for the budgeted pool. The original H24 blend reached 90.96% with a smaller 1,560 km radius but 193.64 km loss. Matching historical budgets did not equalize future widths.
- The raw pool reduced the 2025 count of windows below 80% from 22 to 21 of 192 and raised the worst window from 25% to 50%. On the two additional schedules mean minimum rose from 75.73% to 75.93%. On the diagnostic schedules it fell from 75.52% to 74.61%. The budgeted pool produced 27 windows below 80% on the primary schedules.
- Restricting the prespecified comparison to windows with at least ten matches retained 178 of 192 windows in 2025. Mean minimum was 78.23% for H24 and 75.25% for the primary combination. Small samples alone do not explain the reduction. See the [threshold check](results/h25-v1/scores-2025/minimum10.csv).

## Paired uncertainty

The H24 procedure uses 10,000 paired resamples of launches and aligned calendar cycles, retaining staggered starts together. The ranges below are crossed launch and 40-day block percentiles for exploratory pool minus H24. Also see [launch-only and 80-day ranges](results/h25-v1/intervals.csv), [all primary results](results/h25-v1/comparison.csv) and [2025 omission checks](results/h25-v1/pool/2025/influence.csv).

| Year | Radius change, km | Coverage change, percentage points | Loss change, km |
|---|---:|---:|---:|
| 2023 | −16.73 [−55.01, 16.61] | −0.37 [−1.16, 0.43] | −7.46 [−18.16, 0.61] |
| 2024 | −14.67 [−119.93, 92.26] | +0.21 [−0.71, 1.06] | −13.94 [−25.96, −4.79] |
| 2025 | −27.33 [−75.38, 6.39] | +0.73 [0.04, 1.60] | −3.11 [−8.60, 1.87] |

All three radius-change ranges span zero. The budgeted pool had a clearer 2025 radius decrease of 107.88 km [38.73, 188.88] but gave up 0.20 points of coverage. The ranges condition on fixed fits and six launches from four cohorts. They do not account for refitting uncertainty, model selection or independent future weather. These results justify testing the pool alongside H24, without replacing the reference.

## Reproduction and handoff

Use the existing project environment in PowerShell. Retain checksums and intermediate group files. The bridge stage deliberately uses 2023 for dense training and 2024 for testing. Do not mix its feature caches with the opposite roles in the two original years.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
function Invoke-H25Module {
    python -m @args
    if ($LASTEXITCODE -ne 0) { throw "Failed module $args" }
}
Invoke-H25Module research.h25_audit
Invoke-H25Module research.h25_freeze
foreach ($year in 2024,2022,2025,2023) { Invoke-H25Module research.h25_features $year }
foreach ($phase in 'freeze','2024','2022') { Invoke-H25Module research.h25_model $phase }
Invoke-H25Module research.h25_report 2025
Invoke-H25Module research.h25_pool freeze
Invoke-H25Module research.h25_report 2023
foreach ($year in 2025,2023) {
    Invoke-H25Module research.h25_pool $year
    Invoke-H25Module research.h25_missing $year
}
foreach ($phase in 'freeze','2023','2024','score') { Invoke-H25Module research.h25_bridge $phase }
Invoke-H25Module research.h25_transfer rehearse
Invoke-H25Module research.h25_summary
Invoke-H25Module pytest -q tests
Invoke-H25Module research.verify_area2
```

The [transfer rehearsal](results/h25-v1/transfer/inputs.json) reproduced 4,379 rows across all variants. After the H24 annual transfer succeeds, run `python -m research.h25_transfer run` with the same environment. No extra IDs are required beyond H24's [696 eccentric panel members](results/h24-v1/transfer/norad-ids.txt). The H16 study uses a different set of 406. A complete annual archive covers both. No 2026 performance has been measured.

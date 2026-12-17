# H23 | How well do uncertainty estimates transfer to unfamiliar launches?

**The benefit of denser historical training transferred. The ability to shrink radii without sacrificing coverage was inconsistent.** Keep the full model as the reference. Carry the broader geometric average and the coverage-oriented alternatives into the later-year comparison. None met the strict goal across both panels and both sets of schedules.

## Which observations were held out?

The [split](results/h23-v1/split.csv) covers 45 launch identifiers with 8,133 distinct catalogue IDs on the membership lists. Some members had no eligible observation. Each test group was excluded from both fitting and scale estimation. Prior elements of the object at prediction time are still needed for features.

- **17 launches** from H16 and H20 were divided into five folds. The H22 familiar reference used those launches' 2024 data. Its mean minimum fell from 79.94% to 77.23% when whole launches were withheld and loss rose from 96.92 to 100.75 km. Withholding also reduces training size.
- **28 additional launches** from H12–H15 tested the full H22 standalone learner trained on 17 source launches. These 28 had appeared elsewhere in the project. Older H21 controls could have used those groups during training, so they are excluded from this comparison.
- **Broader training** was exploratory. For each H12–H15 test cohort, models added 2024 examples from the other three cohorts. No target cohort entered its fit. For the original five folds, all 28 additional launches entered training. This tests a different training population. It does not replicate a single fixed model on 28 untouched groups.

The [primary protocol](H23_PROTOCOL.md) used 2025 starts 24, 34, 44 and 49 at 40-day intervals. There were 79,940 primary matches, 39,864 diagnostic matches on starts 37 and 42, and 40,378 further matches on starts 28 and 38. Independent SGP4 replay of all 160,182 comparisons agreed within 4e-12 km. Repeated objects, dates, forecast horizons and target epochs make the row counts dependent. The outcomes measure 30-day catalogue disagreement, not true positional error or collision probability.

## Coverage, size and loss

Each row averages over launches and schedules equally. Within a schedule, coverage is the fraction of errors inside the radius. Mean minimum averages the lowest window coverage in each schedule. Loss is 0.90 quantile pinball loss in km. Smaller radius is useful only alongside adequate coverage and loss.

| Panel | Method | Coverage | Mean minimum | Mean radius (km) | Loss (km) |
|---|---|---:|---:|---:|---:|
| 17 | Original full | 93.06% | 77.23% | 1,228.0 | 100.75 |
| 17 | Prespecified pool | 93.43% | 78.71% | 1,227.6 | 98.18 |
| 17 | Broader average | 92.76% | 76.03% | 1,206.6 | 98.51 |
| 17 | Extra protection | 93.08% | 77.75% | 1,207.5 | 97.30 |
| 17 | Compromise | 93.08% | 77.75% | 1,207.4 | 97.30 |
| 28 | Original full | 89.64% | 75.30% | 937.8 | 122.34 |
| 28 | Prespecified pool | 89.62% | 76.34% | 918.4 | 123.18 |
| 28 | Broader average | 90.28% | 75.02% | 935.5 | 113.02 |
| 28 | Extra protection | 91.14% | 77.75% | 994.3 | 110.62 |
| 28 | Compromise | 90.48% | 76.74% | 948.9 | 114.35 |

![Radius versus minimum coverage relative to the original full tree](results/h23-v1/transfer.png)

The prespecified pool combined the full and simple trees after estimating their relative size on past source observations. Its radius saving on the 17 launches was only 0.03%. On the 28 launches it missed the 90% coverage target and increased loss. The simple tree's size after scaling was 1,320.0 versus 1,228.0 km on the folds and 912.4 versus 937.8 km externally. Past scaling did not achieve exact size matching. A uniform 5% cut worsened mean minima by 2.27 and 1.89 points.

The [fold-derived taper](H23_FOLLOWUP.md) cut radius by 3.33% in folds, but external coverage dropped to 88.83%. Halving it yielded 89.26% externally. Only 24 of 3,861 sparse source examples had eccentricity above 0.1, compared with 1,417 of the additional 17,865 source examples. The weak transfer of some eccentric groups motivated [broader training](H23_BROAD.md). This association does not isolate eccentricity as the cause.

The broader geometric average lowered primary loss on 11/17 and 28/28 launches. Its external size saving of 0.24% reversed under some single-launch omissions. Mean minimum dropped by 1.20 and 0.28 percentage points. Both are within the initial two-point tolerance but neither is zero. On offsets 122 and 317 combined, coverage declined from 81.81% to 77.71% in folds and 84.30% to 81.50% externally.

Extra protection retained the larger estimate on eccentric orbits, capped at twice the original. It improved external mean minimum by 2.45 points at a 6.03% size cost. H12 alone remained near 82% coverage. The [compromise](H23_STRESS.md) instead used the geometric average for eccentric orbits and protected positive revision shocks. It lowered loss on 14/17 and 26/28 launches. Only 5/17 and 6/28 saw both smaller radii and no decline in mean minimum. On external day 317, coverage rose from 82.14% to 84.47%.

## Additional dates and remaining risks

On starts 28 and 38, the compromise raised mean minima from 69.38% to 70.65% in folds and 71.98% to 73.38% externally. Mean radius increased by 0.11% and 2.08% respectively. External coverage reached 89.56%. All four sensitivity methods missed all five Meteor 8 observations at offset 238. Even limiting the extra schedules to windows with at least ten matches left the compromise's worst window at 29.17% in folds and 20% externally. Do not discard small groups when reporting failures.

Spreading a fixed training budget across dates raised mean minima from 58.87% to 74.72% in folds and 63.45% to 69.95% externally compared with eight sparse dates. External loss rose from 124.48 to 129.02 km. Using all dense examples improved both minima and loss relative to both smaller samples. Multiple exploratory comparisons and reused dates require later-year verification.

[All methods and scopes](results/h23-v1/comparison.csv) · [Paired launch changes](results/h23-v1/changes.csv) · [Failure dates](results/h23-v1/failures.csv) · [Window-size sensitivity](results/h23-v1/validation/sensitivity.csv) · [External omissions](results/h23-v1/broad/external/omissions.csv)

## Resume and reproduce

Run in PowerShell with the existing local environment. The runner verifies cached fits, per-group feature tables and predictions. Keep the local model files paired with their original checksums. Stop on a failed receipt.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
function Invoke-H23Module {
    python -m @args
    if ($LASTEXITCODE -ne 0) { throw "Failed module $args" }
}
Invoke-H23Module research.h23_split
Invoke-H23Module research.h23 freeze
Invoke-H23Module research.h23 folds
Invoke-H23Module research.h23_report folds
Invoke-H23Module research.h23 external
Invoke-H23Module research.h23_report external
foreach ($m in 'research.h23_followup','research.h23_half') {
    foreach ($phase in 'freeze','folds','external') { Invoke-H23Module $m $phase }
}
Invoke-H23Module research.h23_check
foreach ($phase in 'freeze','prepare','folds','external') { Invoke-H23Module research.h23_broad $phase }
foreach ($phase in 'freeze','folds','external') { Invoke-H23Module research.h23_stress $phase }
Invoke-H23Module research.h23_transfer rehearse
Invoke-H23Module research.h23_summary
Invoke-H23Module research.h23_validate
Invoke-H23Module pytest -q tests
```

The H23 transfer rehearsal reproduced the original, broader average and extra-protection predictions on 4,229 historical H16 rows. After the H17–H22 transfer sequence and H22 supplement, run `python -m research.h23_transfer run`. This covers nine H16 groups and uses their held-fold models. It cannot establish 2026 performance on the 28 additional launches. No 2026 result has been measured.

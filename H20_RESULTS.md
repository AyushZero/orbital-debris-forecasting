# H20 | Worst-window reliability on unused launches

The H19 lower bound improved average worst-window coverage over the unadjusted blend by 1.95 percentage points. The prespecified solar adjustment added another 2.11 points and retained 13.9% lower loss than fixed inflation. Its average minimum was 0.54 points below fixed. The exploratory 95% floor plus solar adjustment cleared both fixed-control comparisons across the new and earlier groups.

![Date-level mean coverage by launch schedule](results/h20-v1/coverage.png)

The figure averages launches at each date. The table first takes each launch's lowest coverage within each schedule, then averages those minima equally. The single worst window is shown separately.

## Design and timing

We screened 21 previously unused launch associations. The smaller remaining catalogue groups motivated a threshold of 20 distinct matched IDs and at least four windows with ten matches in each of 2024 and both 2025 schedules. We specified this change before screening. Eight launches qualified. Three also met the earlier 30-ID criterion. Launch designators and object IDs were checked against the earlier cohorts. Dates and weather overlap prior development. The test requires local 2024 calibration. See the [protocol](H20_PROTOCOL.md), [candidate inventory](results/h20-v1/inventory.csv) and [selection](results/h20-v1/selected.json).

The 1,596 calibration matches and 3,019 evaluation matches were replayed against raw SGP4 outputs to within 2e-12 km. The two 2025 schedules had 1,545 and 1,474 comparisons from 221 distinct objects in total. There were also 20,976 absent object-window combinations, 285 stale records, 20 short histories and 244 missing targets in the eligible groups. The membership includes historically catalogued objects, including many absent throughout 2025. Estimates apply to matched catalogue observations. [Availability](results/h20-v1/availability.csv) and [replay](results/h20-v1/replay.csv)

The floor raises the blend to at least 85% of the fixed radius. The solar adjustment multiplies the radius by up to 1.15 when the latest seven-day average F10.7 is below the preceding 21-day average. The last day used is four days before the cutoff, respecting the earliest possible forecast origin. Feedback restarts for each eight-window schedule. Forecasts have 29–31 day matched horizons and a five-day embargo on previous labels.

## Prespecified comparison

| Method | Mean minimum | Single worst | Windows below 80% | Coverage | Gap (pp) | Loss (km) |
|---|---:|---:|---:|---:|---:|---:|
| Fixed multiplier | 63.38% | 11.76% | 15/128 | 89.93% | 3.57 | 134.67 |
| H18 blend | 58.78% | 6.67% | 15/128 | 89.76% | 3.12 | 111.98 |
| H19 85% floor | 60.73% | 13.33% | 14/128 | 90.52% | 3.06 | 118.41 |
| 95% floor alone | 62.93% | 17.65% | 13/128 | 91.35% | 3.30 | 123.07 |
| Blend plus solar | 60.67% | 11.76% | 14/128 | 90.44% | 2.74 | 109.23 |
| 85% floor plus solar | 62.84% | 17.65% | 13/128 | 91.21% | 2.72 | 115.95 |

The primary rule met the prespecified comparison against the H19 floor and the fixed model's loss. Its average minimum increased from 48.19% to 52.42% on the schedule beginning on day 20. Both rules reached 73.27% on the day-40 schedule. Restricting minima to windows with ten or more matches gave identical pooled minima. Its weakest window covered just 3 of 17 Ariane 1986 matches on day 260. [Full table](results/h20-v1/macro.csv) and [window denominators](results/h20-v1/windows.csv)

The primary advantage over the floor in mean minimum and over fixed in loss persisted after every single-launch and single-position omission, with forecast paths held fixed. Three launches met the earlier 30-ID criterion, Titan 1965, Cosmos 397 and Delta 1975. On these, average minimum rose from 42.01% for the floor to 47.65% for floor plus solar, versus 46.71% for fixed. Corresponding losses were 113.54, 110.94 and 124.06 km. Titan 1968 had a median altitude near 35,476 km. Omitting that group yielded 61.13% versus 60.43% for fixed, with loss of 129.91 versus 150.94 km. This sensitivity matters when interpreting the result for low orbits. [Omission checks](results/h20-v1/sensitivity.csv)

## Exploratory follow-up

After scoring, we examined a stronger floor with solar scaling and an extra H17 factor for unusually steep flux declines. These use the original thresholds. The earlier comparison pools six overlapping H19 schedules. Results share dates and previously inspected weather conditions.

| Rule | New mean minimum | New loss (km) | Earlier mean minimum | Earlier loss (km) |
|---|---:|---:|---:|---:|
| Fixed | 63.38% | 134.67 | 67.30% | 125.83 |
| 85% floor plus solar | 62.84% | 115.95 | 67.87% | 119.17 |
| 95% floor plus solar | 67.35% | 120.75 | 70.06% | 121.46 |
| 85% floor plus solar and peak | 75.04% | 113.20 | 67.87% | 120.03 |
| 95% floor plus solar and peak | 77.81% | 119.13 | 70.06% | 122.40 |

The 95% floor plus solar scaling reduced low windows from 15 to 11 on new groups and 77 to 62 on earlier schedules. Mean group median radius increased from 734 to 771 km on the new groups. Its worst window covered 8 of 28 matches. With peak protection, the worst window shifted to day 120 on Titan 1965, covering 10 of 26. Overall coverage reached 93.93% and the absolute gap rose to 3.93 points. The additional peak factor hit its 1.5 cap on day 260. Excluding dates within 20 days of that cutoff shrank the peak contribution at the 95% floor from 10.46 points to 0.51 points. It added no mean-minimum benefit on the earlier groups. This favors testing the simpler solar-adjusted 95% floor for transfer. [Exploratory results](results/h20-v1/exploratory/macro.csv) and [factor ledger](results/h20-v1/exploratory/factors.csv)

## Reproduction

Run from the project root with PYTHONPATH=.deps, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1 and MPLBACKEND=Agg. Completed years and group receipts support restart.

~~~powershell
python -m research.h20 prepare
python -m research.h20 2024
python -m research.h20_report freeze
python -m research.h20 2025
python -m research.h20_report report
python -m research.h20_stress
python -m research.h20_transfer rehearse
python -m pytest -q tests
~~~

The transfer rehearsal reproduced all 3,019 historical rows for the six companion variants. Following H17, H18 and H19 transfer on the requested 2026 records, run python -m research.h20_transfer run. That later-year comparison uses the nine previously designated H16 launches. The new eight-launch study is complete with existing records.

# H13 orbital geometry validation

The [fixed design](H13_PROTOCOL.md) used the existing Space-Track archives and frozen H03 model. We chose launch groups absent from earlier forecast comparisons. All seven passed the timing screen. Each group supplied its own 2024 calibration errors. We evaluated 5,735 forecasts for 924 distinct fragments in 2025. Only 40 rows involved IDs absent from the 2024 matched sample. Another 769 eligible histories lacked a later match. [Inventory](results/h13-v2/inventory.csv) and [coverage audit](results/h13-v2/coverage.csv)

![Loss and coverage](results/h13-v2/comparison.png)

## Results

Group means receive equal weight. Quantile loss penalizes both overly wide radii and misses. Absolute coverage gap is the mean of the seven absolute differences from 90%. The last column averages each group's least-covered window.

| Adjustment | Mean loss (km) | Coverage | Absolute gap (pp) | Mean window minimum |
|---|---:|---:|---:|---:|
| H12 group factor | 165.92 | 90.23% | 3.59 | 76.87% |
| Eccentricity | 152.26 | 89.95% | 3.16 | 75.76% |
| Perigee | 153.60 | 89.34% | 3.65 | 72.73% |
| Both | 149.72 | 89.28% | 3.32 | 72.87% |

Both coordinates reduced mean loss by 9.8% relative to the H12 factor. Eccentricity alone gave the smallest average coverage gap of these four methods. The joint adjustment reduced the mean absolute coverage gap by 0.27 percentage points but lowered the average window minimum by 4.00 points. [All nine methods](results/h13-v2/macro.csv)

| Launch group | Pairs | Group loss | Joint loss | Annual joint coverage | Worst window |
|---|---:|---:|---:|---:|---:|
| Agena 1970-025 | 1,653 | 101.94 | 94.83 | 82.4% | 53.3% |
| Delta 1975-052 | 1,265 | 60.60 | 54.35 | 90.4% | 74.1% |
| SL-16 1992-093 | 952 | 210.86 | 190.20 | 88.2% | 79.2% |
| Ablestar 1961-015 | 1,272 | 131.05 | 123.72 | 85.2% | 64.8% |
| Centaur 2014-055 | 161 | 38.79 | 37.18 | 96.9% | 80.0% |
| Ariane 2 1989-006 | 151 | 328.48 | 267.43 | 90.7% | 78.6% |
| Pegasus 1994-029 | 281 | 289.72 | 280.31 | 91.1% | 80.0% |

Each bootstrap draw resamples catalogue IDs with all their observed windows. Of seven paired 95% ranges, only Centaur's included zero. These 5,000-draw percentile ranges condition on the observed weather and 2024 calibration. All seven equal-object loss differences were negative. The analysis uses catalogue agreement and repeated tracking. The 53.3% Agena window had 180 matched forecasts. Calibration under changing conditions remains a limitation. [Paired estimates](results/h13-v2/paired.csv), [windows](results/h13-v2/windows.csv), [tail and coverage metrics](results/h13-v2/summary.csv), [orbital strata](results/h13-v2/strata.csv)

## Recovery

The first inventory assumed five-digit catalogue IDs. Among the candidates, 573 catalogue entries needed leading zeroes for matching. We corrected the reader before scoring. Use results/h13-v2 for all results. The older inventory in h13-v1 is superseded. Checks include the five-day embargo, table digests, matched ID and epoch uniqueness, and [direct replay](results/h13-v2/replay.csv) of all 12,200 discrepancies. The project environment and original H03 checkpoints are required. Run each command from the repository root. Repeating a stage verifies cached group receipts.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h13 prepare
python -m research.h13 2024
python -m research.h13_geometry freeze
python -m research.h13 2025
python -m research.h13_report
python -m research.h13_plot
python -m pytest -q tests
python -m research.verify_area2
~~~


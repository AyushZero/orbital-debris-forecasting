# H12 validation on unused debris groups

H12 used 1,312 catalogue comparisons from 2024 to calibrate radii for 1,089 comparisons from 245 distinct fragments in 2025. The three selected launches and their IDs were absent from the previous model development and transfer cohorts. IDs can recur between years and within a year. The protocol fixed the candidate groups, timing thresholds and comparisons before the timing screen and error calculation. [Protocol and NASA sources](H12_PROTOCOL.md)

## Eligibility

| Launch group | 2024 pairs | 2025 pairs | 2025 matched IDs | Eligible 2025 histories without a target |
|---|---:|---:|---:|---:|
| SL-14, 1991-056 | 622 | 569 | 92 | 92 |
| Centaur, 2018-079 | 420 | 340 | 96 | 167 |
| AMC-14 Breeze-M, 2008-011 | 270 | 180 | 57 | 138 |

The Arabsat Breeze-M group failed the minimum of 30 distinct IDs in 2025, with 26. Each included group had eight windows that met the timing threshold. All timing-matched pairs scored successfully. Missing targets are counted after the origin age and prefix requirements. Comparison is conditional on a subsequent element within tolerance. [Timing inventory](results/h12-v1/inventory.csv) and [window eligibility](results/h12-v1/coverage.csv)

## Error radius results

Mean 0.90 quantile loss is in kilometres. Lower is better. Coverage compares observed error against the predicted radius, with a nominal target of 90%.

| Group | Frozen loss | 2024-adjusted loss | 2024 group constant loss | Frozen → adjusted coverage | Lowest adjusted window |
|---|---:|---:|---:|---:|---:|
| SL-14 | 346.42 | 156.59 | 217.45 | 99.3% → 92.1% | 87.7% |
| Centaur | 135.99 | 135.06 | 170.16 | 91.5% → 92.6% | 81.2% |
| AMC-14 | 576.06 | 569.46 | 623.68 | 87.8% → 86.7% | 77.3% |

The adjusted radius beat the frozen enhanced tree, local constant, frozen history tree and B-star-only radius on mean loss in all three groups. The global constant scored 567.15 km for AMC-14, slightly below the adjusted model's 569.46 km. SL-14 provided the largest improvement. Its median radius shrank from 4,240 km to 1,038 km. Centaur and AMC-14 gains relative to the frozen tree were about 0.7% and 1.1%. Every group had at least one adjusted window below 90% coverage. [All methods and strata](results/h12-v1/summary.csv) and [window scores](results/h12-v1/windows.csv)

All Centaur and AMC-14 test forecasts exceeded the maximum eccentricity in the original calibration set. AMC-14's adjusted coverage was 72.2% for the 18 forecasts below 450 km estimated perigee and 88.3% for the remaining 162. Its raw error 90th percentile was 2,364 km overall. Only 17 rows across all three groups belonged to IDs absent from their 2024 matched pool. Three groups, repeated observations, and unobserved errors for unmatched histories limit generalization. The study measures agreement with later catalogue fits.

## Reproduction

The existing Space-Track SATCAT and 2024–25 archives suffice. Use the previous project environment and checkpoints. Each archive extraction verifies ZIP integrity and saves a digest. Each cohort-year has a scoring receipt. The 2024 per-group calibration receipts are required before 2025 scoring. The report checks the embargo and directly replays all raw discrepancies from the audited element pairs. [Replay scores](results/h12-v1/replay.csv)

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h12 prepare
python -m research.h12 2024
python -m research.h12 2025
python -m research.h12_report
python -m pytest -q tests
python -m research.verify_area2
~~~


# Later-year transfer and Fregat coverage

The [frozen protocol](CALENDAR_PROTOCOL.md) specified the calendar comparisons. The simple selector restricts corrections to median B-star phase and consensus and can retain raw SGP4. The full selector also permits two learned corrections. Both reset for each group and calendar year. All positions use a common TEME epoch. The radius estimates describe raw SGP4 disagreement with subsequent catalogue fits. They cannot establish physical accuracy.

![Annual performance](results/calendar-v1/comparison.png)

## Archive checks

The four ZIP integrity checks succeeded. Archived manifests include SHA-256 digests. We matched catalogue IDs from the four previously studied groups. Rows outside the archive's named year were excluded to prevent overlap, then records after the recorded decay day and repeated ID–epoch pairs were removed. Keep the [eligibility and missingness table](results/calendar-v1/coverage.csv) with any report. The 2018 and 2019 extracts contained 475,719 candidate pairs with a missing checksum on one or both lines. These were retained when the orbital fields parsed and the independent numeric field checks agreed. The older data therefore have weaker integrity evidence. No present checksum failed in these selected extracts.

| Year | Selected records | Retained records | Matched forecasts | Both endpoint TLEs checksummed |
|---|---:|---:|---:|---:|
| 2018 | 427,540 | 415,862 | 6,794 | 1,152 |
| 2019 | 376,559 | 367,572 | 7,169 | 1,189 |
| 2024 | 512,282 | 371,151 | 6,095 | 6,095 |
| 2025 | 429,659 | 337,365 | 4,967 | 4,967 |

[Direct replay](results/calendar-v1/verification.csv) reproduced all 25,025 raw discrepancies from the extracted lines. The earlier model fits a historical tree on 2018 histories and log-transformed raw discrepancy. The 2019 calibration multiplier was 1.060. Its constant comparator was 99.26 km. Even with a larger fit sample than H03, this model undercovered all eight later samples. Coverage ranged from 18.6% to 87.0% approximately. Multiple factors changed, including weather, object availability and orbit distribution. The early model had no Fregat fit examples. Its outputs remain separate from the original H03 models.

## Annual comparisons

The [position summary](results/calendar-v1/positions.csv) gives medians and percent changes. The [radius summary](results/calendar-v1/radii.csv) gives coverage, its range across windows, median radius and quantile loss in km. Each launch-year folder also contains coverage, per-window decisions, metrics and individual predictions. Historical years only use the simple positions. The later years include both families of error models. Negative percentage changes below favour the correction.

| Year | Group | Raw km | Simple change | Full change | Constant loss | Frozen ML loss | Frozen coverage |
|---|---|---:|---:|---:|---:|---:|---:|
| 2024 | NOAA 16 | 850.46 | −12.9% | −9.6% | 718.5 | 504.0 | 96.2% |
| 2024 | Cosmos 1275 | 192.54 | +12.5% | +33.7% | 269 | 293.6 | 98.9% |
| 2024 | Fregat | 3,492.18 | −0.3% | −0.3% | 3,512.5 | 1,657.9 | 69.5% |
| 2024 | DMSP F13 | 774.39 | −10.3% | −6.4% | 1,014 | 519.3 | 93.0% |
| 2025 | NOAA 16 | 422.18 | +1.1% | +2.0% | 506 | 378.1 | 95.5% |
| 2025 | Cosmos 1275 | 95.78 | +0.3% | +0.3% | 237 | 146.0 | 98.4% |
| 2025 | Fregat | 2,419.25 | 0.0% | −1.9% | 2,426.0 | 1,197.1 | 72.7% |
| 2025 | DMSP F13 | 313.62 | +9.4% | +15.6% | 563.1 | 347.7 | 94.7% |

The original ML radius improved mean quantile loss over its constant comparator in seven of eight group-years. The selector with learned candidates reduced median discrepancy versus the simple selector in only one, Fregat in 2025. These calendar tests involve repeated IDs and shared environmental conditions. They cannot be treated as eight independent events.

## Fregat and exploratory recalibration

The highest eccentricities in [training and calibration](results/calendar-v1/fregat-audit/support.json) were 0.03446 and 0.04302, respectively. [Fregat diagnostics](results/calendar-v1/fregat-audit/diagnostics.csv) show that 702 of 703 earlier H07 matches and 767 of 780 later matches exceeded the calibration maximum. At the exact 30-day horizon there were 10 invalid propagations in 2024 and one in 2025. These counts can overlap missing labels. At matched epochs all scored successfully. Of 940 later eligible origins, 160 lacked a target within tolerance.

[Exploratory strata](results/calendar-v1/fregat-audit/strata.csv) show coverage below 450 km estimated perigee of 66.1% in 2024 and 62.7% in 2025, versus 71.6% and 79.0% at higher perigee. The sign of the coverage gap between histories with maximum observation gaps above and below three days changed between years. Neither finding identifies a cause. Unobserved labels may reflect selective tracking.

After seeing these results we multiplied the original radius by the empirical 90th-percentile error-to-radius ratio from the previous period for each group. We used H07 to calibrate 2024 and 2024 to calibrate 2025. A five-day embargo was enforced and factors stayed fixed within each test year. [Pooled comparisons](results/calendar-v1/prior-period/summary.csv) and [window results](results/calendar-v1/prior-period/windows.csv) show lower loss than the original radius in seven of eight cases. Fregat coverage reached 90.1% and 91.3%. Cosmos 1275 fell to 78.5% in 2025. Only 2–11 rows per group-year involved IDs absent from the previous matched period, so generalization to newly observed objects remains untested. The recalibration rule needs fresh confirmation.

## Reproduce from the workspace root

Preserve the earlier H03 and H07 results. Use the existing research environment. Re-run a failed step using its saved receipt. Never edit a frozen input to bypass a hash check. The first extraction attempt left partial historical files. The archives command below handles both file formats. The current data and evaluation modules use version 2 manifests for the union of CSV fields and recovery of rolling scale values.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.calendar_archives
python -m research.calendar_data
python -m research.calendar_fit
python -m research.calendar_eval
python -m research.calendar_report
python -m research.fregat_audit
python -m research.calendar_recalibrate
python -m research.calendar_verify
python -m pytest -q tests
python -m research.verify_area2
~~~


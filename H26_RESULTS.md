# H26 | Closing the historical calibration study

The comparison clock changes measured coverage without changing the forecast model or radius. Keep H24 as the historical reference. No new calibration or accuracy claim follows. These are propagated catalogue proxies with shared errors.

| Year | H24 all matched | Common rows / matched | Common at catalogue time | Same rows at 30 days | Empty windows of 192 | Mean schedule minimum at 30 days |
|---|---:|---:|---:|---:|---:|---:|
| 2023 | 88.82% | 2746 / 5897 | 87.39% | 92.04% | 4 | 72.97% |
| 2024 | 92.10% | 2685 / 5774 | 90.74% | 93.70% | 1 | 75.69% |
| 2025 | 91.14% | 1809 / 4379 | 91.36% | 95.21% | 2 | 79.14% |

First restrict to strict brackets within 24 hours on each side, then change time on identical rows. Coverage and loss weight the 24 launch-schedules equally. Original metrics replayed within 1e-9. Moving only the nearest reference to the fixed clock produced 92.03%, 93.70% and 95.33%. Thus averaging the two vectors accounts for little of the difference. Median reference separations were 1.02, 0.98 and 0.94 km. The two sides disagreed on H24 coverage for 0.11%, 0% and 0.11% of retained pairs.

In 2025 AMC 14 day 194 went from 18/28 to 8/12 after selection and 12/12 at fixed time. Centaur 14 day 244 went from 1/4 to 1/1 and stayed there. That one case cannot establish recovery. Selection depends on launch and phase. In 2023 Centaur 14 retained 26% near perigee versus 38% near apogee, while CZ-3C retained 42% versus 27%. Eligible-phase weighting cannot recover missing outcomes. The 12-hour filter kept 875, 912 and 540 scored rows. At 48 hours the respective counts were 4351, 4077 and 3041, excluding 347, 301 and 333 pairs without original scores.

| Year | Fixed minus matched H24 loss, km | Fixed raw pool minus fixed H24, km |
|---|---:|---:|
| 2023 | −56.90 [−137.27, 2.41] | −2.32 [−18.30, 9.42] |
| 2024 | −27.70 [−86.98, 14.50] | −15.29 [−36.85, −1.72] |
| 2025 | −6.21 [−35.06, 19.80] | −3.11 [−8.76, 0.56] |

Crossed launch and 40-day block 95% percentile ranges, 10,000 paired draws with seed 2601. No time draws rejected in either block design. Only six launches, overlapping years and fitted models limit inference. No independent ground truth or prospective validation.

## Reproduction

Follow [the protocol](H26_PROTOCOL.md). From the original workspace run `python -m research.h26_score`. Completed years verify and resume. For each year under `results/h26-v1/<year>/analysis/`, summary.csv contains every sensitivity, windows.csv the primary comparisons, phase.csv transitions and speeds in km/s, standardized.csv phase-weighted rates, agreement.csv reference diagnostics and intervals.csv all contrasts (block_days 0 means launch-only). See [2023](results/h26-v1/2023/analysis/summary.csv), [2024](results/h26-v1/2024/analysis/summary.csv) and [2025](results/h26-v1/2025/analysis/summary.csv). Original panel counts preserve exclusions.

If 2026 data arrive, complete the H24 and H25 annual transfers first, then run `python -m research.h26_score 2026`. This guarded path is untested on future data. It requires supported launch-schedules. No further H experiments are queued.

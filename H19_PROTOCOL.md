# H19 | Chronological calibration of the H18 blend

Compare H18 fixed inflation and the H18 blend on two additional 2025 schedules starting on days 30 and 40 with eight cutoffs at 40-day spacing. Reuse the nine launches, 2024 calibration and existing quantile learner. The original day-50 and H17 schedules provide reference results. Forecast intervals partly overlap across schedules. Restart calibration for each schedule and keep the 2026 comparison pending.

Use three fixed methods. Each can read outcome rows from the two most recent fully matured windows within its own schedule, with the latest matched epoch at least five days before the earliest current origin across groups. Require ten labels per contributing group and at least three contributing groups. The group pool uses the 90th percentile finite-sample order statistic of error divided by the unadjusted blend. The pooled factor is the median of eligible group factors. In the absence of eligible labels use identity.

- Signed calibration uses the geometric mean of the pooled and group-specific factors with missing group factors replaced by the pooled value. Take its square root and clip to [0.90, 1.15].
- Fixed-radius fallback uses an arithmetic mean of fixed and blend radii for a group when its recent unadjusted blend coverage is below 85% and fixed coverage is higher. Use the unadjusted blend otherwise.
- Combined calibration applies the signed factor to the fallback radius.

The main candidate is signed calibration. The other methods help isolate the effects of fallback and signed scaling. Assess equal-launch and equal-schedule mean absolute group coverage gap and quantile loss, as well as the share of windows below 80%, mean minimum and mean miss severity. Require lower gap than the H18 blend, lower loss than fixed inflation and no increase in the number of low-coverage windows to claim a candidate meets the development objectives. Report per-schedule trade-offs. Test for date sensitivity by omitting the same window position from both additional schedules in the scores. Retain all methods and failures. No post-outcome changes to the rules.

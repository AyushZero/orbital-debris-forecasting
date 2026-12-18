# S04g | Can orbital history improve initial conditions?

## Design and selection

We used the [frozen protocol](S04G_PROTOCOL.md). The historical audit used only the 146 S04 training objects. We ended the fit at the last observation at least two days before the last prefix state, then forecast to that state. The median gap was 2.48 days. With fixed area, the pooled median position discrepancy fell from 17.35 km to 14.95 using all available history and 13.71 using the latest seven days. Corresponding p90 values were 79.43, 71.29 and 73.87 km. We chose seven days for the smaller median and fewer fallbacks. These are development results.

On the seven-day audit, 135 fits were usable, six histories were sparse and five fits failed stability checks. Median scaled design condition number was 9.75. Median absolute fitted-history along-track drift was 5.51 km/day. Median linearized RMS dropped from 20.33 to 5.89 km, but 89 fits hit a bound. A good fit inside the prefix need not extrapolate. Changing p alters both the radius and speed at fixed eccentricity. This is a restricted two-parameter state model. Independent clipping of a ridge solution does not in general minimize a box-constrained objective.

| Cloud | Tracks | Matched | After exclusions | Tested |
|---|---:|---:|---:|---:|
| Fengyun | 2375 | 1561 | 1417 | 32 |
| Iridium | 511 | 366 | 222 | 32 |
| Cosmos 2251 | 1227 | 887 | 743 | 32 |
| Cosmos 1408 | 1783 | 1388 | 1292 | 48 |

The cohort requires a future catalogue match. This conditions results on tracking and survival. Epochs determine forecast length, but target states enter only scoring. We reproduced fit-only normalization, reused five control checkpoints and locked both panels before integration. The pilot joint network uses one event-excluded seed and a different training budget. The early comparison is within known clouds. Cosmos 1408 is a separate event for these weights, previously studied elsewhere in this project. Other catalogue analyses have used this population. The same 2009 collision generated two of the early clouds. Intervals resample objects within cloud and condition on fixed weights and weather histories. They cannot quantify event-level uncertainty.

## Reproduction

From the local research workspace with Python 3.11, set PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run each module with python -m in order. Resume an interrupted stage by repeating its command.

1. research.s04g_state produces the [audit](results/s04g-v1/audit.csv).
2. research.s04g_freeze saves [choices](results/s04g-v1/choices.csv).
3. research.s04g_score saves [early](results/s04g-v1/early/individual.csv) and [transfer](results/s04g-v1/transfer/individual.csv) scores.
4. research.s04g_report verifies receipts and computes [summary](results/s04g-v1/summary.csv), [paired ranges](results/s04g-v1/contrasts.csv) and [geometry](results/s04g-v1/cases.csv).
5. research.s04g_diagnose saves [drag sensitivity](results/s04g-v1/diagnostics.csv).

## Thirty-day results

**Keep the unchanged selector for the earlier clouds. The state fit failed the advance criterion on both panels.** Values are km against later catalogue fits. Early columns average three within-cloud statistics. Transfer contains one later event.

| Method | Early median | Early p90 | Transfer median | Transfer p90 |
|---|---:|---:|---:|---:|
| Fixed | 427.5 | 4977.2 | 9420.9 | 13510.8 |
| Fixed + fit | 427.7 | 5000.8 | 9420.9 | 13505.9 |
| Selector | 266.8 | 3415.9 | 9614.8 | 13576.8 |
| Selector + fit | 286.9 | 3385.4 | 9667.9 | 13581.4 |
| Selector + p update only | 285.8 | 3385.1 | 9665.4 | 13581.4 |
| Selector + full history | 301.2 | 3381.8 | 9614.8 | 13576.8 |
| Joint | 417.6 | 4195.4 | 7987.9 | 13564.2 |
| Joint + fit | 390.7 | 4156.4 | 8042.9 | 13564.2 |

The primary median difference was +20.1 km [−45.0, +62.1], with 43 wins, 10 ties and 43 losses. The p90 change was −30.5 [−44.6, +59.2]. Fengyun changed from 142.8 to 149.5, Iridium from 307.4 to 430.8 and Cosmos 2251 from 350.3 to 280.5. Pooled median absolute along-track discrepancy grew from 193.1 to 216.9 km, while radial and normal medians remained near 10 and 18 km. Removing the phase update changed the combined median by only 1.1 km. The joint model improved by 27.0 km on the early median, but its interval [−78.3, +15.4] includes zero for fitted minus raw.

The secondary selector versus fixed difference was −160.6 km [−265.3, −52.0] with 72 wins out of 96. Its p90 interval crossed zero. Transfer reversed the median point estimate to +193.9 [−4570.0, +3420.6]. The primary transfer difference was +53.1 [0, +124.4] with 3 wins, 34 ties and 11 losses. Even the lowest transfer median was nearly 8000 km. No method supports conjunction screening here.

## Failure mechanisms and limits

* The selector fit reverted on 10 early and 34 transfer objects. All 14 usable transfer fits clipped. In early clouds, 50 clipped fits had a median paired change of +22.4 km and 36 unclipped fits −8.0. These post hoc strata differ in difficulty. Switching from fixed to selected area reversed the sign of the p correction on 12/85 jointly usable early fits and 4/7 transfer fits. The estimator can absorb force error.
* Three successful early selector forecasts and 19 successful transfer selector forecasts exceeded 10000 km, unchanged in count by fitting. Two of the three largest early errors (33998 and 34113) triggered fallback. Large phase separations also project into the radial direction. The transfer radial median of 6572 km for the original selector makes linear along-track interpretation unreliable.
* All 768 early runs integrated. Eight transfer failures came from two IDs across four selector variants and retained the 20000 km penalty. A [replay](results/s04g-v1/replay.csv) with 600 s samples (python -m research.s04g_failure) failed at both 60 and 30 s steps just after day 25.83 for 50052 and 14.92 for 50064. Last sampled heights were 133–134 and 130 km, approaching the 120 km model floor. Selected areas were 0.182 and 0.131 m²/kg. Fixed area completed at both steps. This supports excessive simulated decay under these assumptions. It does not establish actual reentry.
* A follow-up should test regularized state and force estimation together on training histories, with a separate validation horizon and realistic weather uncertainty. Do not select a clipping rule or model from these test errors.

In the secondary phase ablation, applying only the fitted p update improved 73 early scores, tied 10 and worsened 13 relative to applying both corrections. Its median contrast was −1.14 km [−1.96, −0.10]. This small exploratory difference does not rescue the combined fit relative to unchanged initialization. On transfer the joint versus fixed median contrast was −1433 km [−3449, +380]. These secondary ranges have no multiplicity adjustment.

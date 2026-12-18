# S09 | Low-altitude drag and short-arc orbit fitting

**Keep the full-prefix fit as the comparison baseline.** Segmentation reduced simulated lower-boundary exits from four to two among 103 matched 30-day forecasts. Neither panel met the [advance criterion](S09B_PROTOCOL.md). A completed trajectory can still miss by nearly an Earth diameter. All distances measure disagreement with later TLE-derived catalogue positions. Physical re-entry and tracking accuracy remain unknown.

## Short-arc test

We compared a raw catalogue start with the learned effective area, the S07 full-prefix fit, a last-arc fit, segmented fitting, and segmented rescue only after full phase or domain rejection. Each fit uses one bounded linear update and at most four reverse passes over the history duration. Backward windows span at most three days. They have separate phase and semilatus rectum corrections and share one relative area adjustment. Shared observations contribute once. The newest valid final arc supplies the start, with raw fallback if the final arc fails. All arms use the same 60 s profile dynamics and completed-day weather persistence, with no forecast resets.

On 146 training prefixes, holding back at least two days with a common 0.08 m²/kg initialization avoided use of later prefix features. Median errors were 16.20 km raw, 7.53 full, 6.05 last and 6.43 segmented. The segmented difference was −1.11 km [−2.41, +1.09]. No forecast failed. This test alone gives little evidence of long-horizon improvement.

We excluded prior panels, including S08 supplements, and locked 32 new fragments per 2009 parent and 64 from CZ-6A (2024) before checking target availability. Half per cloud came from the lowest prefix-end perigees and half by salted hash from the remainder. These are relative strata within familiar events. The chronological S08 selector used five seeds with 41 earlier Fengyun histories for 2009 and 146 earlier histories for 2024. We froze estimates before scoring. At 7 ± 0.5 days, 47 and 56 matched. At 30 ± 1 days, 43 (19 Cosmos 2251 and 24 Iridium) and 60 matched. Missing targets stayed missing. The two horizons need not contain identical objects.

### Thirty-day position discrepancy in km

Each entry gives median / p90. For 2009 each statistic is the equal-weight mean of the two cloud statistics. Exits cost 20,000 km. Across five methods and two horizons there were 18 penalties in 1,030 scores.

| Method | 2009 collision | 2024 CZ-6A |
|---|---:|---:|
| Raw | 2,087 / 11,429 | 8,584 / 13,862 |
| Full | 2,051 / 10,351 | 2,749 / 13,925 |
| Last arc | 1,663 / 10,914 | 3,767 / 13,440 |
| Segmented | 1,978 / 11,130 | 3,141 / 12,769 |
| Rescue | 2,051 / 8,924 | 2,749 / 13,893 |

| Segmented versus full | Median difference and paired 95% interval (km) | Wins / ties / losses | Exits | Successful errors above 10,000 km |
|---|---:|---:|---:|---:|
| 2009 | −73 [−1,395, +2,820] | 12 / 11 / 20 | 1 → 0 | 4 → 6 |
| 2024 | +392 [−1,018, +2,380] | 31 / 4 / 25 | 3 → 2 | 13 → 12 |

Both upper limits exceed zero. The 2009 p90 also rose 779 km. Intervals use 10,000 paired within-cloud bootstrap draws (seed 909), conditional on fitted weights, shared event/weather and available matches. They omit between-event and retraining uncertainty. Secondary comparisons are exploratory.

At seven days full → segmented gave 123 → 248 km and 200 → 177 km. At 30 days the pooled low-perigee and hash stratum medians were 4,524 → 7,868 (19) and 228 → 381 (24) for 2009, then 9,624 → 8,038 (30) and 1,442 → 1,341 (30) for 2024. Stratum medians do not aggregate linearly to the primary statistic.

Of 18 full phase rejections among 128 starts, 13 had usable segmented fits. Only five rejected starts had 30-day targets. All five could be fitted, with three improvements and two tied failures. This limited coverage prevents a reliable rescue claim. Catalogue absence cannot establish decay.

### Along-track and failure diagnostics

On common successful pairs, pooled median absolute transverse error at seven days changed from 122 to 215 km (2009, n=46) and 200 to 177 km (2024, n=56). At 30 days it stayed at 1,550 km (n=42) and rose from 2,219 to 2,565 km (n=57). The median ratio of absolute transverse to total error for full fits was 0.953 and 0.981 at 30 days. Among misses over 10,000 km it fell to 0.437 and 0.360. A large angular separation projects onto the radial axis as well. Transverse distance alone cannot measure accumulated phase. These post hoc common-success summaries exclude exits only for component analysis.

We reproduced S07 parameters and profile outcomes on all five object-horizon pairs with failures. Switching to local density without refitting left four full-fit lower exits. The finer local run agreed on all five classifications. Days below are elapsed model times. Successful endpoints give km.

| ID | Horizon | Full profile | Full local | Segmented local | Raw 0.02 profile |
|---|---:|---:|---:|---:|---:|
| 34272 | 30 | 27.33 d | 12,367 km | 10,114 km | 732 km |
| 34282 | 7 | 1.92 d | 2.72 d | 2.72 d | 2,270 km |
| 61324 | 30 | 14.22 d | 17.13 d | 12,548 km | 13,061 km |
| 61437 | 30 | 21.54 d | 24.83 d | 8,530 km | 3,261 km |
| 61438 | 30 | 13.32 d | 15.42 d | 13,220 km | 6,049 km |

Both fixed-area controls completed for every case. They change the initial state policy and area together. This failure-selected comparison cannot identify which change helped or justify a fallback chosen using future outcomes.

## Density and numerical controls

The [development audit](S09_PROTOCOL.md) used ten training histories below 500 km (nine Cosmos 2251 and one Fengyun), 12 eccentric synthetic orbits and one high-apogee control. We compared the spherical profile, geodetic height lookup and local NRLMSIS 2.0 with rigidly rotating air. Local and geodetic variants interpolate log density ratios from step boundaries on a three-hour predictor path. Early predictor exits hold the last valid correction until refresh (10 local and 8 geodetic blocks in high-area synthetic runs, none on training tracks). Local density is an empirical sensitivity model. The 120–2,100 km spherical limits are solver boundaries.

On the first Kepler ellipse, median local/profile drag work was 0.631 (range 0.521–1.492) on training tracks and geodetic/profile was 0.889. Within 50 km of minimum height, median local work fractions reached 79.7% on training and 86.8% on synthetic orbits. Stationary/rotating air work ratios were 1.036 and 0.986. Against 1,536 equal-time samples, moving from 8 to 32 samples per revolution reduced worst offset error from 19.38% to 0.109% on synthetic orbits and 5.25% to 0.030% on training tracks. This checks quadrature separately from time integration.

Among 164 trajectories, 30 exited including repeated controls. At 0.02 m²/kg the 12 synthetic runs per density had 1 / 0 / 0 lower exits for profile / geodetic / local. At 0.10 they had 6 / 4 / 5. The upper control exited in all eight runs. On training tracks the retrospective out-of-fold selector and the fixed control gave different conclusions.

| Area | Profile median / p90 km | Geodetic | Local | Local minus profile median, paired 95% interval km |
|---|---:|---:|---:|---:|
| Fixed 0.02 | 4,860 / 13,682 | 5,610 / 13,423 | 5,782 / 10,995 | +922 [+20, +5,683] |
| Selector | 3,369 / 11,937 | 2,127 / 12,136 | 1,874 / 12,548 | −1,496 [−4,183, +566] |

Local won 1/10 fixed and 6/10 selector comparisons. Only selector/profile exited (34444, day 25.30). Its local alternative missed by 12,444 km. The small sample and dependence on assumed area preclude replacing the profile.

Sampled frame conversions agreed within 10 cm and successful profile replays within 0.71 mm. Halving both step and block preserved all 26 synthetic local classifications but shifted endpoints by up to 37.4 km. Isolating block length at 30 s shifted endpoints by up to 48.8 km and exits by 83 minutes. Isolating step at three hours gave 68.5 km and 330 s. On 20 training runs the combined refinement moved endpoints by up to 19.19 km. Exit times are approximate.

## Reproduction

From the repository root use the research environment in [TASKS.md](TASKS.md). Run each line with python -m followed by the module and any argument, in order.

~~~text
research.s09_physics
research.s09_summary
research.s09_refine
research.s09_arcs dev
research.s09_select
research.s09_arcs collision
research.s09_arcs transfer
research.s09_score
research.s09_report
research.s09_failures
research.s09_along
~~~

Local artifacts under results/s09-v1 include physics/trajectories.csv, diagnostics/paired.csv, refine/sensitivity.csv, selection/coverage.csv, per-ID estimates and forecasts, report/{summary,paired,counts}.csv, exits/replay.csv and along/transverse.csv. Preserve the original receipts and all S09 IDs as inspected. No new neural weights were trained.

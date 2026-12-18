# S07 | Fitting state and effective drag together

## Internal development

The [development protocol](S07_PROTOCOL.md) used 146 training objects only. Three object folds held out 50, 49 and 47 objects. We refitted the original five-seed selector within each split. Every held forecast from the unchanged selector reproduced its selected grid error within tolerance. This removes self-fitting of the area prior on these objects, though the design itself draws on earlier studies of these clouds. Other training fragments can have later epochs. This is retrospective model development.

The fit uses the whole observation prefix. The reverse integrator starts at the last catalogue state. The signed angle between the propagated and observed radii in the observation plane, multiplied by observed radius, gives a phase residual in metres. We linearize with respect to phase distance, semilatus rectum and relative area. A bounded ridge solve updates these parameters together or separately. The neural selector provides the starting area. This differs from a jointly trained neural density correction. The full history, angular residual and parameter bounds also differ from S04g, so differences between studies cannot isolate one change.

| Variant | 7 d median, km | 30 d median, km | 30 d p90, km |
|---|---:|---:|---:|
| Selector | 43.3 | 299.2 | 1750.8 |
| State only | 30.7 | 266.5 | 1676.1 |
| Area only | 51.8 | 452.7 | 2738.7 |
| Coupled | 23.9 | 205.8 | 2515.2 |

These are equal-weight means of within-cloud statistics. The 7-day sample has 120 matches, the 30-day sample 146. The coupled 30-day median change was −93.4 km [−130.5, −19.5], but the p90 change was +764.4 km [−1766.0, +978.4]. One common failure (34444, perigee 254 km) received 20000 km in every method. The successful count above 10000 km fell from five to four. State only met both development point criteria but lost on 78 objects and won on 64.

## What the histories show

* Median absolute phase curvature was 0.377 km/day² forward and 0.378 backward. The 10 objects below 500 km perigee had medians of 11.39 and 12.25, compared with 0.334 and 0.330 above. The low group had a higher median coupled error (3691 versus 3369 km for the selector). Only three objects had starting area at or below 0.02 m²/kg, making the area split weak evidence.
* Two reverse histories crossed the angular branch and one did so forward. Both reverse cases exceeded the fit cutoff and two more objects lacked four observations. Median reverse projection discrepancy was 52 m, but it reached 28981 km on 34444. Unwrapping cannot resolve unknown full revolutions between sparse samples.
* Among 142 fits, median absolute correlation between p and area sensitivity columns was 0.965. Median scaled condition number was 65.4 overall and 825.6 below 500 km. Halving differences changed phase, p and area columns by median relative norms of 0.0018%, 0.046% and 0.0014%. Stability of a derivative does not establish identifiability. The effective area may absorb density, state or force errors.
* In particular, large area reductions worsened trajectories 33985, 34288, 34336, 33812 and 34278. Their perigees were below 550 km. We chose this threshold after inspecting development errors. The [validation protocol](S07B_PROTOCOL.md) tested reverting to the original selector below that threshold.

[Development scores](results/s07-v1/orbit/individual.csv) · [Diagnostics](results/s07-v1/orbit/strata.csv) · [Paired intervals](results/s07-v1/orbit/paired.csv)

## Frozen validation on additional objects

**The 550 km rule failed the primary early-cloud criterion. On the 2024 event it met the criterion against the original selector, but the advantage over fixed drag remains uncertain.** Keep these results separate. No universal replacement is supported.

We excluded previous selector, pilot and extension IDs and used 24 additional matched objects per early cloud. The August 2024 CZ-6A upper-stage event is a distinct launch from the earlier 2022 study. The [NASA event account](https://ntrs.nasa.gov/api/citations/20240012650/downloads/ODQN%2028-4_final.pdf) supplies identification and timing. From the local Space-Track annual archive and SATCAT we selected 705 members, obtained tracks for 664, found 540 eligible 30-day comparisons, and used 48 in hash order. The extraction kept 83590 epochs and discarded 23732 duplicate records. The source was restricted to 120 days. The selected 30-day origins had complete window opportunity. The generic preparer's window_cut field assumes 426 days and should not be used for this shortened window. See [selection flow](results/s07-v1/reserve/flow.csv).

We used the entire S04 control training set and checked its normalization and all five checkpoints. Both panels were frozen before scores. Each row uses a common forecast origin and target across methods with persistence weather and full forces. Reference states come from later catalogue fits. All results condition on available labels and immediate access to historical elements and prior daily drivers. The 2009 parents share a collision. The 10000-draw paired intervals resample objects within cloud and condition on the fitted models. They cannot quantify variation over future events.

| Forecast | Early 7 d median | Early 30 d median | Early 30 d p90 | CZ-6A 7 d median | CZ-6A 30 d median | CZ-6A 30 d p90 |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 43.5 | 424.6 | 3277.6 | 119.0 | 1539.5 | 12267.4 |
| Selector | 37.7 | 252.2 | 2241.9 | 359.1 | 6203.0 | 13593.2 |
| State only | 25.8 | 218.4 | 2264.8 | 408.3 | 6415.1 | 13665.7 |
| Area only | 48.7 | 376.8 | 2287.7 | 82.3 | 1127.2 | 10738.7 |
| Coupled | 20.3 | 217.6 | 2196.6 | 47.6 | 1125.8 | 10821.9 |
| Guarded | 20.3 | 217.6 | 2328.0 | 54.4 | 1178.4 | 11277.8 |

All distances in km. Seven-day counts were 62 early and 45 transfer. Thirty-day counts were 72 and 48. The separate horizons should not be interpreted as growth curves for identical samples.

### Early clouds

Guarded minus selector at 30 days was −34.6 km [−109.3, +26.4], 44 wins, six ties and 22 losses. Its p90 increased by 86.1 km [−44.1, +146.9]. The medians changed from 121.7 to 77.5 in Fengyun, 274.6 to 299.1 in Iridium and 360.2 to 276.1 in Cosmos 2251. At seven days, the change was −17.4 [−27.6, −8.6]. The rule used the selector on six objects, one of which would already revert because of large angular discrepancy. All 804 integrations or reused forecasts had scores without failures. One successful 30-day miss exceeded 10000 km per method.

### 2024 event

Guarded minus selector at 30 days was −5024.5 km [−6197.4, −3028.3], with 32 wins, 11 ties and five losses. The p90 change was −2315.5 [−6131.2, +108.8]. Successful misses above 10000 km fell from 13 to eight. The rule retained the selector on ten low-perigee objects. Of these, two already triggered fallback. One other coupled fit reverted above 550 km. The guard worsened six cases and improved two compared with uniformly applying the coupled estimator. The data support a change to effective drag on this event more clearly than they support the particular altitude threshold.

Half the original areas were at the 0.2 m²/kg upper limit. Coupled fitting lowered 42/48 areas, raised none and reduced the median from 0.200 to 0.038. Median absolute reverse curvature was 10.59 km/day² and the median scaled condition number was 853. Halving the phase perturbation changed that derivative by 13.9% at the 90th percentile. The area-only and coupled 30-day medians differed by just −1.4 km for coupled minus area [−600.2, +545.6]. A common shift in effective drag could explain much of the gain. These quantities cannot establish physical area or density recovery.

### Sensitivity and failures

* Exploratory guarded minus fixed differences were −207.1 km [−308.4, −140.9] early and −361.1 km [−1080.6, +880.6] on transfer. Resampling the seven transfer origin weeks together within each week gave [−1291.4, +491.0] against fixed and [−6232.7, −2009.3] against the selector. These blocks still share forecast days and seven weeks are few. Secondary intervals have no multiplicity adjustment.
* The 558 transfer scores included five penalties, all on 61342. Its 418 km perigee and 3.35 rad reverse discrepancy triggered fallback. The unchanged 0.147 m²/kg estimate failed after the day 27 output at both 60 and 30 s steps, while fixed drag completed. The separate numerical backend reproduced the successful control and coupled errors on the worst guarded cases (34402 and 61282) at 60 s. Halving the step changed the reported discrepancies by less than 0.6 km. These spot checks do not resolve force bias or verify physical decay.
* Large absolute errors remain incompatible with operational conjunction screening. The next development test should compare global scale changes against individual variation with the same force model and training budget. Reserve new objects before selecting any candidate.

[Early summary](results/s07-v1/early/summary.csv) · [Early pairs](results/s07-v1/early/paired.csv) · [Transfer summary](results/s07-v1/transfer/summary.csv) · [Transfer pairs](results/s07-v1/transfer/paired.csv) · [Step replay](results/s07-v1/checks/replay.csv) · [Area changes](results/s07-v1/sensitivity/area.csv) · [Secondary intervals](results/s07-v1/sensitivity/pairs.csv)

## Reproduction

Use the local Python 3.11 environment with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m with each module in order. Resume interrupted stages with the same command and tag. The transfer import needs the original SATCAT and 2024 annual archive.

1. research.s07_crossfit
2. research.s07_orbit
3. research.s07_report
4. research.s07_reserve
5. research.s07_freeze
6. research.s07_validate
7. research.s07_audit
8. research.s07_sensitivity

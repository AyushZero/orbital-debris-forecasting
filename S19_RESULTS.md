# S19 | Why did some 30-day forecasts miss by over 10,000 km?

**Four completed extreme forecasts were 96–103 degrees behind the catalogue position in the target orbital plane.** A fifth forecast left the propagator's altitude domain. Halving the integration step changed none of these classifications. Retain guarded S13 and investigate how to estimate drag separately from initial orbital state when historical fits hit their bounds.

We followed the [protocol](S19_PROTOCOL.md) on 105 previously studied objects from the 2009 collision. All 378 original S13 discrepancies and available signed RTN components reproduced. The 420 additional replays covered three component ablations and a step check at day 30. The force sensitivity study below came after inspecting the results. No new event, training or model selection was involved.

## Corrections to the initial state and effective area

The factorial comparison holds each retained parameter at its S13 value, with no refitting. Raw uses the catalogue start and 0.08 m²/kg. State adds the longitude and semilatus rectum shifts. Area changes only the effective area-to-mass ratio, which affects both drag and solar radiation pressure. Values are 30-day catalogue discrepancies in km for the 101 accepted starts.

| Configuration | Median | Mean | p90 | Successful errors above 10,000 km |
|---|---:|---:|---:|---:|
| Raw | 407.86 | 1,048.88 | 2,330.83 | 3 |
| State only | 255.69 | 1,032.27 | 2,554.60 | 3 |
| Area only | 338.20 | 960.00 | 2,278.90 | 3 |
| Full S13 | 170.57 | 911.78 | 2,422.13 | 3 |

The **primary** difference in medians, full minus state only, was −85.12 km with paired 95% interval [−219.87, +11.22]. There were 75 improvements and 26 regressions. Cosmos 2251 fell from 165.32 to 116.88 km (50 objects) and Iridium from 534.63 to 342.20 km (51). The secondary state contribution, full minus area only, was −167.64 km [−220.09, −60.12], with 66 improvements and 35 regressions. Full minus raw was −237.30 km [−310.06, −120.92]. The full model had worse p90 than raw and area only. These 10,000 paired within-parent bootstrap draws (seed 1919) condition on fitted parameters and a single event. Secondary contrasts have no multiplicity adjustment. The ablations cannot identify true physical parameters or separate neural contributions from the historical fit.

Four rejected fits used the unchanged fallback and had a median of 8,658.91 km. Including them gives 176.77 km for S13, 228.64 for coupled physics and 157.95 for exploratory S18 MC. All three retained four extreme successes and one 20,000 km penalty.

## Timing and phase

All forecasts used actual elapsed times to the nearest eligible catalogue epoch. The first three panels have different coverage. Geometry summaries exclude failed endpoints only.

| Nominal day | Matches | Actual days | Median absolute offset, h | Median absolute along-track, km | Median absolute angle, degrees |
|---|---:|---:|---:|---:|---:|
| 1 | 84 | 0.52–1.46 | 2.86 | 4.05 | 0.032 |
| 3 | 98 | 2.06–3.98 | 4.62 | 8.11 | 0.065 |
| 7 | 91 | 6.51–7.44 | 3.41 | 22.74 | 0.182 |
| 30 | 105 | 29.04–30.81 | 4.32 | 174.06 | 1.414 |

At large angles the radial projection includes the curvature of the orbit. For 35490 the radial projection was −8,413 km while the difference in geocentric radii was only −4.24 km. The signed angle uses atan2 of along-track displacement and target radius plus radial projection.

| ID | Start | Day-30 km | Angle, degrees | Radius difference, km | Normal, km | Largest catalogue gap, days |
|---|---|---:|---:|---:|---:|---:|
| 34514 | Accepted | 11,214 | −100.22 | −198.93 | −3.13 | 12.24 |
| 34612 | Accepted | 10,447 | −96.19 | +210.16 | +2.69 | 5.55 |
| 34768 | Accepted | 11,754 | −102.52 | +295.01 | −2.49 | 3.07 |
| 35490 | Fallback | 10,899 | −101.02 | −4.24 | +2.95 | 6.53 |
| 34444 | Fallback | 20,000 penalty | — | — | — | 5.01 |

Across 4,034 samples including starts, none of the four completed extremes had a detected wrap. Gaps can hide complete turns. For 33788 the endpoint was +55.46 degrees but the nearest-turn history reached +415.46 degrees. For 34444 a jump of 179.88 degrees makes the turn count especially unreliable. Intermediate observations were used only to diagnose forecasts.

## Numerical and screening checks

For 104 successful pairs the median 30 s versus 60 s endpoint separation was 0.055 km and maximum 4.94 km. The four extreme successes shifted by less than 0.8 km each. Both steps first sampled 34444 below the 120 km floor after 2,105,460 s (24.37 days), before its 29.37-day target. The 60 s run moved from 121.35 to 118.34 km and the 30 s run from 120.02 to 118.46 km. This establishes a model-domain failure. It does not verify real reentry.

The predeclared prefix flags missed most of the five extreme outcomes. Rejection caught 2/5 with two false positives, perigee below 445 km caught 2/5 with four false positives and modeled loss above 370 m caught 1/5 with two false positives. This sample is too small to validate a screening rule.

## Post hoc force sensitivity

All three accepted extreme cases had historical fits at the three upper bounds (+3,000 m shift, +60 m semilatus rectum, 0.2 m²/kg area). Fifteen accepted starts shared this pattern. After observing it we logged a stress test on all 15 and all four fallbacks. With state fixed, altering log density scales drag. Doubling effective area while halving density doubles solar pressure at fixed drag coefficient times density and area. This separates force multipliers at a given state, though trajectories subsequently differ.

| Perturbation | Saturated median km | Improved / 15 | Fallback median km | Fallback failures |
|---|---:|---:|---:|---:|
| S13 control | 2,506.21 | — | 8,658.91 | 1 |
| Half drag | 2,702.86 | 2 | 9,816.72 | 0 |
| Double drag | 2,111.29 | 13 | 11,462.29 | 1 |
| Double solar pressure | 2,503.62 | 7 | 8,527.03 | 1 |

Doubling drag reduced 34612 from 10,446.81 to 2,127.43 km. For 34514 and 34768 the reductions were only 166 and 166 km. Halving drag kept 34444 in domain but left 8,661 km discrepancy. The stress test cannot separate density, coefficient, effective area or missing dynamics. No multiplier was adopted. Next test whether a prefix-only historical validation arc can constrain drag independently of the state shifts. Check identifiability and tail risk before any fresh event evaluation.

## Reproduction

Use the local research environment with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Keep S12, S14, S15 and S18 artifacts and original cleaned tracks.

~~~text
python -m research.s19_replay
python -m research.s19_report
python -m research.s19_stress
python -m pytest -q
~~~

Under results/s19-v1, replay contains per-object checkpoints, scores.csv and trace.csv. Report tables in report include objects, summary, paired, timing and flags. The stress directory contains 19 control replays, 57 perturbations and boundary.csv. Resume using the same commands with verified inputs.

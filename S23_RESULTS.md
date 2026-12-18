# S23 | Reconstructing a breakup from early observations

**The working example recovered a simultaneous release at 44.926 s against an injected 45 s.** A shared epoch helped timing recovery, but did not consistently improve the 24-hour position forecast over independent epochs. The most useful implementation change was initializing the nonlinear fit from a linear velocity estimate. It eliminated all 11 late-observation failures in the ordinary independent fits.

## Run the example

From the repository root with the project's Python dependencies installed, run the following PowerShell commands. No catalogue download or training checkpoint is needed for this example.

~~~powershell
$env:PYTHONPATH = ".deps"
$fit = python -m research.breakup examples/release_observations.json --refine-outliers | ConvertFrom-Json
$fit.release_seconds
$fit.shared | Select-Object id, area, rms, failed, refinement
~~~

The [input](examples/release_observations.json) contains a six-component parent state (position m, velocity m/s), a release window in seconds after that state, and tracks with distinct IDs, ordered seconds and inertial XYZ positions in metres. Use at least three fragments, each with at least three epochs after the window and before 86,400 s. The parent and observations must use the same ideal inertial frame. The estimator assumes central gravity, J2, a rotating synthetic exponential atmosphere, a parent area-to-mass ratio of 0.02 m²/kg and a common instantaneous release. It is intended for controlled trajectories in this model. Real catalogue elements, raw sensor angles and civil timestamps require separate processing and validation.

The [entry point](research/breakup.py) returns independent estimates and shared-time refits. Each shared result contains inertial velocity impulse dv (m/s), effective area per mass (m²/kg), residual RMS (m per coordinate), solver flags and a position at 24 h after the parent epoch. Check failed_fits, fallback and any failed_refinements. A converged fit can still be inaccurate. The optional refinement assumes 10 m coordinate noise. The two earlier solver modules are retained to reproduce the research comparisons.

## Experiment and primary result

The [protocol](S23_PROTOCOL.md) moves the true times into the interior of a 0–240 s bracket. Three synthetic releases of 12 fragments each conserve 100 kg total mass and zero net impulse with 5 kJ of prescribed relative kinetic energy. Release times are 45, 120 and 195 s. Measurements have independent 10 m coordinate noise. We simulated truth at 30 s and fit at 60 s. The held-out endpoint is 24 h after the parent epoch. Mass, injected parameters and endpoint positions do not enter the inverse solver. The common estimate is the median of converged individual epochs followed by refitting each fragment at that time. It is not a joint momentum-constrained fit.

The original 504 fits include all failed optimizations at their final iterate. Values below are pooled across 36 fragments in three releases. P90 is the 90th percentile of endpoint distance.

| Schedule and method | Median time error (s) | Median impulse error (m/s) | Median area error | Median endpoint (m) | P90 (m) | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Hourly, assumed midpoint | 75.000 | 0.4847 | 35.25% | 1,219 | 15,186 | 0 |
| Hourly, known time | 0 | 0.0049 | 1.94% | 283 | 626 | 0 |
| Hourly, independent | 0.392 | 0.0056 | 1.68% | 291 | 601 | 0 |
| Hourly, common | 0.074 | 0.0050 | 1.89% | 286 | 630 | 0 |
| Hours 4–6, independent | 0.590 | 0.0103 | 11.76% | 1,083 | 24,897 | 11 |
| Hours 4–6, common | 0.056 | 0.0091 | 5.42% | 862 | 1,397 | 0 |

The primary hourly median fell 5.03 m with 22 improvements and 14 regressions, but p90 rose 29.18 m. The common estimator failed its preference rule. Release-specific median differences were −16.12, +58.48 and −35.90 m. The results support reporting a shared physical epoch when simultaneity is justified, without claiming superior forecasts. No population inference is warranted from three releases.

## Numerical fixes and remaining failures

**Impulse initialization.** The [follow-up](S23_FOLLOWUP.md) estimates a starting velocity impulse with four additional trajectory evaluations. Across the 288 comparable preliminary and shared fits, failures fell from 80 to 24. All 216 ordinary fits converged after initialization. All 24 remaining failures came from applying soft-L1 directly. The working command uses ordinary initialized fitting. Its clean hourly median and p90 were 286.44 and 630.45 m. The two stages used medians of 115 and 77 trajectory evaluations respectively, including finite differences and initialization. Residual net momentum magnitudes for the three hourly shared reconstructions were 0.117, 0.273 and 0.086 kg m/s using injected masses for evaluation only.

Late independent endpoint median fell to 849 m and p90 to 1,698 m after initialization. Conversely the late common median worsened from 862 to 886 m and p90 from 1,397 to 1,440 m. A successful optimizer alone cannot overcome sparse sampling.

**Contamination.** We shifted one coordinate by 300 m at hour five in three tracks per release. The original direct soft-L1 solver failed 36 preliminary and 33 shared fits. Its shared median endpoint error was 14,018 m. Even with the initializer, direct robust fitting failed 23 preliminary fits and one shared fit. We do not recommend that procedure.

The optional post hoc remedy starts from the converged ordinary shared fit and fixes its release time. If a coordinate residual exceeds 50 m, the solver tries soft-L1 refinement at scale 10 m. It retains the ordinary answer if optimization fails or the robust objective fails to decrease. No held-out endpoint is consulted.

| Subset | Count | Median before → after (m) | P90 before → after (m) |
|---|---:|---:|---:|
| Deliberately damaged | 9 | 1,260 → 508 | 1,978 → 818 |
| Unaffected in same releases | 27 | 283 → 283 | 606 → 606 |
| Entire contaminated panel | 36 | 330 → 294 | 1,515 → 685 |

The option improved eight damaged tracks. Seed 23 fragment 0 worsened from 317 to 1,258 m. All 99 unaffected forecasts across the three panels were unchanged. No refinement failed. These remedies were evaluated on the same synthetic examples that motivated them. They have no independent confirmation.

## What real data can support

The verified [S05 timing audit](S05_RESULTS.md) covered 5,896 retained fragments across four catalogue clouds. None had three retained epochs in the first 30 hours after event-date midnight. Only six had three epochs within six hours of their first recorded epoch. The archive cannot validate this early reconstruction procedure. Independent early tracking, a parent state and release-time constraints, appropriate measurement uncertainties and selection information would be needed. Area estimates remain model-dependent. The experiment does not infer a real impact-energy distribution, material failure law or a detection probability.

## Reproduce the study

With the S05 artifacts retained and the project environment active, run in order.

~~~text
python -m research.s23_study
python -m research.s23_report
python -m research.s23_initialized
python -m research.s23_compare
python -m research.s23_refine
python -m pytest -q
~~~

Under results/s23-v1, the root contains locked observations, injected parameters and the original fits. The report folder contains paired contrasts and momentum. The initialized and comparison folders hold the follow-up checkpoint outputs and summaries. The refinement folder contains the final optional updates. The example CLI output was checked against refinement/23-hourly.json. Reissue the same commands to reuse verified checkpoints.

# S25 | What could improve the forecast, and what did the tests show?

Keep the coupled physical fit as the default. Expose its limitations at inference. The [protocol](S25_PROTOCOL.md) preceded the weighting experiment. The bound analysis followed inspection of the failures. S22 had already been scored and stayed outside all S25 experiments. No new training or threshold search took place.

## Literature review and decisions

This targeted review follows the actual failure modes. It does not attempt a systematic survey.

- [Levit and Marshall, section 5.1](https://arxiv.org/pdf/1002.2277) identify weighting by location in the fitting arc and filtering anomalous observations as open improvements. We implemented four-day exponential half-life weights and robust residual weights in the existing fit. The constants are our choices.
- [Geul, Mooij and Noomen](https://repository.tudelft.nl/record/uuid%3Aed3f06c8-628c-46e4-8cf0-eee98f364653) study robust weighted differences for TLE uncertainty with a separate reference orbit. Our Huber update keeps every measurement. Their covariance validation does not carry over to our point predictions.
- [Paul et al., sections 3.2–3.3](https://arxiv.org/pdf/2210.16992) explore how temporally correlated atmospheric errors accumulate. We added paired density scenarios at the daily resolution of our model. Their 18 and 180 minute experiments use different scales. [Thermospheric uncertainty modelling](https://arxiv.org/abs/2201.02067) motivates measuring calibration against density observations before treating ensemble spread as predictive uncertainty.
- [Differentiable propagation by Acciarini et al.](https://arxiv.org/abs/2402.04830) provides a related architecture for learning through a propagator. S12–S13 already differentiate our own numerical trajectories. An additional SGP4 calibration would not isolate the source of the S22 shift.
- [Montaruli et al.](https://conference.sdo.esoc.esa.int/proceedings/neosst2/paper/12/NEOSST2-paper12.pdf) estimate a fragmentation epoch from a single fragment observation using orbit information and parent history. This motivates a separate timing study with a known parent and uncertainty. It cannot validate our inferred impulses from the sparse archive. A single fragment observation in that procedure should not be confused with one uncalibrated position.
- [NASA's two-dimensional collision probability assessment](https://ntrs.nasa.gov/citations/20190028900) describes assumptions and failure checks for encounter-plane calculations. Keep both S24 methods and expose the time-window warning. Real applications would also require validated covariances and dynamics.

## Observation weighting

Each fragment uses the same backward integration, linearized along-track residual b + Jd, bounded solver and priors. Recent weights are normalized to mean one. Robust weights are min(1, 4000 / |residual in m|), with unit weight at zero. Five reweightings leave the prior unchanged. All 295 original controls agreed within the [implementation tolerances](research/s25_weighted.py), including fallback status and failures. These are **190 objects**, with the same 105 collision objects evaluated twice. Each panel has four methods, giving 1,180 rows.

| Panel | n | Coupled | Recent | Robust | Both | Both minus coupled, paired 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Fengyun withheld tail | 85 | 12.02 | 12.17 | 12.03 | 12.92 | +0.91 [−1.44, +3.53] |
| Collision withheld tail | 105 | 8.66 | 8.27 | 8.66 | 7.27 | −1.38 [−2.05, +0.85] |
| Collision day 30 | 105 | 228.64 | 228.64 | 228.64 | 228.64 | 0.00 [−25.48, +34.20] |

Values are median 3D discrepancies in km. We resampled objects in pairs within parent 10,000 times, seed 2525, and differenced the medians. Tail forecasts stop fitting at least two days before the prefix endpoint. The full forecast uses that endpoint as history. Neither the panels nor their errors are independent event draws. All methods had three source failures, zero collision tail failures and one day-30 failure. Each received 20,000 km. Day 30 also had four completed extremes per method.

The combined fit improved 48, tied 18 and worsened 39 day-30 results. The mean rose from 1,303.45 to 1,308.23 km and p90 from 3,288.21 to 3,447.33 km. Collision tail p90 also rose from 75.43 to 75.68 km. The [decision](research/s25_report.py) failed on these criteria and the primary interval. The identical median masks substantial changes.

- Largest regression, 35823. Six of eight observations lost weight in the robust step. Effective area fell from 0.03090 to 0.02135 m²/kg while the semilatus rectum correction stayed at −60 m. Discrepancy rose by 510.35 km.
- Largest gain, 34835. Fourteen of 18 observations lost weight. Area stayed at 0.2 m²/kg and the semilatus rectum correction fell from 60 to 32.48 m. Discrepancy fell by 124.89 km.

Downweighting most of an arc is consistent with systematic model mismatch. The data do not identify which points were corrupted. Weakening the old observations may also weaken constraints on accumulated drag.

## Post hoc failure diagnostic

The [bound audit](research/s25_diagnostics.py) groups the day-30 coupled fit by the number of active constraints at the forecast origin. The command exposes each constraint and the fit status without changing predictions.

| Active limits | n | Median km | p90 km | Completed above 10,000 km | Exits |
|---|---:|---:|---:|---:|---:|
| None | 38 | 30.53 | 136.45 | 0 | 0 |
| One | 14 | 125.42 | 314.23 | 0 | 0 |
| Two | 22 | 599.05 | 3,311.50 | 0 | 0 |
| Three | 27 | 961.53 | 8,186.85 | 3 | 0 |
| Fallback | 4 | 8,658.91 | 17,269.68 | 1 | 1 |

Perigee, drag exposure and observation quality may confound this association. Fallback has only four cases. Keep all forecasts. Any use to predict reliability needs a new event with a rule fixed in advance.

## Atmospheric sensitivity

We perturbed the coupled forecast for the artificial orbit. Each day shares one log-density offset across heights. With standard Gaussian innovations z, set u₀ = z₀ and uₜ = ρuₜ₋₁ + √(1−ρ²)zₜ. Multiply density by exp(0.2uₜ − 0.02), preserving its marginal expectation. The two scenarios use identical innovations across 64 paired paths, seed 2525. Daily correlations 0 and 0.5 and the log standard deviation are illustrative. The fitted area hits 0.008 m²/kg, its lower limit.

| Day | Along-track SD, independent km | Along-track SD, correlated km | 3D distance p90, independent / correlated km |
|---|---:|---:|---:|
| 1 | 0.066 | 0.066 | 0.092 / 0.092 |
| 3 | 0.364 | 0.460 | 0.601 / 0.756 |
| 7 | 1.317 | 1.964 | 2.134 / 2.918 |
| 30 | 10.702 | 17.647 | 17.267 / 27.272 |

All draws completed. Distances are relative to the nominal forecast. No truth trajectory, refitting, state uncertainty, weather forecast validation or empirical coverage is involved. The result illustrates cancellation under independent perturbations. It provides no basis for supplying a covariance to S24.

## Reproduction and scope

Follow [the working example guide](GETTING_STARTED.md) for the three standalone commands. The archive-only scripts run in order with the original sealed S20 and S22 inputs available.

~~~text
python -m research.s25_weighted
python -m research.s25_report
python -m research.s25_diagnostics
python -m research.s25_export
~~~

Local results/s25-v1 contains individual.csv, per-object receipts, diagnostics.csv, report/{summary.csv,paired.csv,decision.json}, demo/{isolated.json,breakup.json,encounter.json}, tests.txt and the previous report and manuscript under archive. The export checks both epoch-six networks against all 41 training histories. Preserve the sealed input hashes. No catalogue files are required for inference on the artificial examples.

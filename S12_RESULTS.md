# S12 | Training a fragment encoder through orbital propagation

**The joint model reduced the day-3 validation median from 6.53 to 4.41 km across 27 matched fragments.** The paired 95% interval for the difference was −4.44 to +1.10 km. The [advance criterion](S12_PROTOCOL.md) required an upper limit below zero. Keep the coupled fit as reference and the trained networks as development candidates. No fresh evaluation labels were used.

## What was trained

The physical fit estimates phase, semilatus rectum and effective area from the 14-day prefix, starting at 0.08 m²/kg. It uses raw fallback for invalid fits. A Deep Sets network reads the seven S04 time-series features, nine global features, three fitted values and a fit indicator. Its outputs add up to ±1 km of phase displacement, ±20 m of semilatus rectum and ±0.04 m²/kg of area, with final area clamped to [0.002, 0.2]. State bounds apply to the learned increment. Area affects drag and solar radiation pressure. These are predictive parameters, with no independent mass, area or density labels.

The network learns through the propagated Cartesian errors at days 1 and 3. Forward-mode complex-step sensitivities through the 60 s full-force RK4 solver feed PyTorch backpropagation. The physical initializer and density law remain fixed during optimization. Each rollout starts once and uses completed-day weather persistence. A partial step for an earlier label leaves the later integration grid unchanged. Shadow and interpolation branches use the real path, so derivatives are local to those decisions.

Each of the joint, state-only and area-only models trained for six epochs at seeds 12 and 13. Only the indicated neural outputs were enabled. Each run used 42 AdamW updates. The final epoch was specified in advance. Ensemble forecasts average the two sets of physical parameters before integration. Training loss averages log(1 + squared position discrepancy in km) across available targets within fragment and adds a quadratic correction penalty.

| Learned outputs | Seed 12 epoch 1 → 6 | Seed 13 epoch 1 → 6 |
|---|---:|---:|
| State and area | 3.835 → 3.607 | 3.813 → 3.516 |
| State | 3.833 → 3.635 | 3.812 → 3.553 |
| Area | 3.833 → 3.797 | 3.831 → 3.781 |

These are online epoch averages. No training target or scored forecast incurred a model-domain failure. The 3,993 scores include seed and ensemble repetitions of 363 object-horizon pairs.

## Validation

Within the previously studied S04 training population, a salted hash reserved ten fragments per cloud before target matching. Normalization used only the 116 training IDs. Of those, 107 contributed gradients, 86 with both labels, two with day 1 only and 19 with day 3 only. The remaining nine contributed to normalization only. Validation IDs were excluded from this fit. Prior experiments had already studied these histories, and the train and validation groups share events and calendar conditions. This is internal validation.

| Median catalogue discrepancy in km | Day 1 (23) | Day 3 (27) | Day 7 (28) |
|---|---:|---:|---:|
| Raw, fixed area 0.08 | 4.91 | 20.37 | 45.23 |
| Coupled physical fit | 3.68 | 6.53 | 12.05 |
| Learned area correction | 3.52 | 5.61 | 10.95 |
| Learned state correction | 1.84 | 4.39 | 11.26 |
| Learned joint correction | 1.77 | 4.41 | 11.26 |

The nearest catalogue epochs within ±0.5, ±1 and ±0.5 days respectively define each panel. Missing matches were left out for every arm. Day 7 was excluded from training. The 30 reserved objects do not all contribute at each horizon. The targets measure disagreement with later catalogue fits.

| Joint minus coupled | Median change km [95% interval] | Wins / losses | Coupled → joint p90 km |
|---|---:|---:|---:|
| Day 1 | −1.90 [−2.92, +0.44] | 16 / 7 | 20.70 → 19.19 |
| Day 3 | −2.12 [−4.44, +1.10] | 19 / 8 | 59.83 → 55.72 |
| Day 7 | −0.80 [−12.08, +2.58] | 19 / 9 | 163.69 → 150.97 |

Intervals resample matched objects in pairs within clouds, maintaining sample sizes, with 10,000 draws at seed 1212. They condition on the fitted models and observed targets. Secondary endpoints and ablations are exploratory. The direction was consistent across joint seeds at day 3 (4.43 and 4.40 km) and day 7 (10.97 and 11.49 km). Two seeds cannot establish stability across training runs.

At day 3 median absolute along-track error fell from 6.16 to 3.35 km. The state-only model reached 4.39 km total median while its maximum stayed at 505.47 km, compared with 202.88 km joint. Area-only had the lowest day-7 median. There is no clear evidence that both heads are necessary for typical accuracy. Training-side coupled → joint medians were 4.46 → 2.94 km (88), 8.14 → 5.45 km (105) and 23.66 → 16.10 km (92). Differences in cohort difficulty limit direct comparisons with validation.

## Influential cases and checks

Cosmos 2251 fragment 33788 had a phase-rejected physical fit. It supplied the largest improvement at all three horizons. At day 3 the error fell from 506.56 to 202.88 km and at day 7 from 3,528.36 to 1,606.67 km. Excluding it post hoc reduced the day-3 mean improvement from 13.16 to 1.99 km and left medians of 5.62 versus 4.20 km. The primary analysis retains it. Fragment 34886 worsened from 2.27 to 5.00 km at day 3 and 6.06 to 13.53 km at day 7.

Day-3 medians rose from 3.91 to 4.71 km on Cosmos 2251 (10), fell from 6.53 to 3.58 km on Fengyun (9) and fell from 14.79 to 9.86 km on Iridium (8). These small subgroups motivate event-separated training checks before broader claims.

- Training example 33812 gave a maximum relative endpoint derivative error of 5.88 × 10⁻⁷ across three columns against real-solver centered differences. Position disagreement was below 1 mm. The trained joint output bias gradient on 35292 agreed to relative error 2.18 × 10⁻⁶.
- Masking all reserved features left training normalization and final joint seed 12 training outputs unchanged. Prefix timestamps matched the cleaned histories. No grid cost columns entered the network.
- Each run reproduced the first update after restarting from epoch 1 exactly. Reloading the final checkpoints reproduced all frozen choices before scoring.

## Reproduction

Use the research environment in [TASKS.md](TASKS.md). Run python -m with the following modules in order.

~~~text
research.s12_data
research.s12_model
research.s12_train
research.s12_score
research.s12_report
research.s12_audit
~~~

Under results/s12-v1, data holds split, coverage, inputs and weather arrays. The six fit subfolders hold all 36 epoch checkpoints, optimizer states, normalizers, loss histories and frozen parameters. Joint final checkpoints are fit/joint-12/epoch-6.pt and fit/joint-13/epoch-6.pt. The score directory contains individual.csv and per-object scores. See report for the paired intervals and decision, check for the solver comparison and audit for influence and gradient checks.

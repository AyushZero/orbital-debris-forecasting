# H18 | Learning uncertainty beyond a fixed multiplier

The prespecified blend lowered mean 90th percentile loss in all nine launch groups on the primary schedule. The absolute gap from 90% coverage increased on both the primary and development schedules. This favors the blend for the stated loss objective. Reliable coverage remains unresolved.

![Paired loss changes and calibration trade-off](results/h18-v1/comparison.png)

## Model and test

We trained gradient boosting on 16,553 matched observations from 2024 in H13, H14 and H15. The new model estimates a conditional 90th percentile of log(1 + catalogue discrepancy in km). It uses prefix geometry, weather, B-star history, disagreement among propagations, hindcasts and a perigee-weighted B-star feature. The 65 km scale in this last feature is a modeling choice. We applied the existing geometry recalibration using each of the nine H16 groups' 2024 data, followed by chronological feedback.

The fixed baseline uses the H14 B-star model and feedback multiplied by 1.093159. The scaled learner uses the same multiplier. The blend takes the geometric mean of those two radii. The direct variant omits the final multiplier. The [frozen design](H18_PROTOCOL.md) specifies the blend as primary.

The additional 2025 schedule begins on day 50 with 40-day spacing through day 330. Its 2,012 matched rows represent 353 objects. The selected launches also had 4,008 absent, 497 stale, 47 short-history and 532 missing-target cases. All 72 launch windows had matches. The groups are familiar and the 30-day forecasts overlap earlier studies. The weather periods and dates are shared across launches. This is a retrospective comparison conditional on successful matching. [Replay](results/h18-v1/replay.csv)

| Schedule and method | Loss km | Coverage | Mean absolute gap, pp | Average minimum | Mean median radius km |
|---|---:|---:|---:|---:|---:|
| Primary fixed | 103.35 | 93.28% | 3.71 | 81.71% | 729 |
| Primary direct | 81.70 | 91.62% | 2.60 | 79.36% | 532 |
| Primary scaled | 85.91 | 93.42% | 3.85 | 83.49% | 582 |
| Primary blend | 89.70 | 94.10% | 4.20 | 83.42% | 655 |
| Development fixed | 133.69 | 87.26% | 4.11 | 63.75% | 815 |
| Development direct | 135.27 | 82.85% | 7.48 | 50.24% | 648 |
| Development scaled | 131.69 | 85.30% | 5.50 | 54.40% | 708 |
| Development blend | 124.84 | 87.05% | 4.60 | 59.20% | 764 |

We weighted launches equally, then averaged the three H17 schedules equally for development. The blend reduced primary loss by 13.2% and development loss by 6.6%. The unscaled direct learner had the best primary loss but undercovered the development schedules. With the blend, mean excess beyond the radius rose from 60.82 to 62.86 km on development data. [Metrics](results/h18-v1/macro.csv)

The primary blend minus fixed loss difference was −13.65 km. A paired bootstrap with 5,000 draws resampled object IDs within each launch, retaining repeated observations. The conditional 95% percentile interval was −18.53 to −8.63 km. Seven of nine individual intervals excluded zero. Dropping one date at a time from scoring yielded primary changes from −15.39 to −12.17 km. All three development schedules also retained lower average loss after each single-date omission. These checks hold fitted models and feedback paths fixed. They cannot establish transfer to independent weather periods. [Paired results](results/h18-v1/paired.csv) and [date sensitivity](results/h18-v1/omit-date.csv)

## Reproduction and later-year evaluation

Use PYTHONPATH=.deps, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1 and MPLBACKEND=Agg.

~~~powershell
python -m research.h18
python -m research.h18_audit
python -m research.h18_transfer rehearse
~~~

The rehearsal reproduced every primary blend radius. The isolated installation repeated the direct fit and paired analysis. The [H17 temporal test](H17_RESULTS.md) has its own frozen comparison. After it has completed with verified 2026 data, run python -m research.h18_transfer run to compare the frozen blend and direct model to the same fixed baseline. Until then the temporal result is pending.

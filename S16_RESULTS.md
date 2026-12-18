# S16 | Training population and normalization

**Changing feature scaling did not rescue the low-perigee expansion.** At day 3 the S15 median gap of +1.449 km decomposed into +1.454 km for changing the optimizer population and −0.005 km for changing the normalization population. Both uncertainty intervals include zero. Keep the guarded S13 development comparator. The [advance rule](S16_PROTOCOL.md) failed, so no fresh event was opened.

## Design

We reused the [S15 pair lists](S15_RESULTS.md) and the 105 previously studied collision fragments. L means expansion with 22 low-perigee Fengyun histories and M means expansion with 22 higher-perigee controls matched by target availability and prioritized by observation count and epoch. The first letter specifies which population supplies optimizer updates. The second specifies which population supplies feature means and standard deviations. Each normalizer uses 63 pre-2009 source prefixes. No collision observation enters the normalization statistics.

All eight joint networks used seeds 12 and 13, the same six epochs, four updates per epoch, 57 scheduled objects and 98 short-horizon targets per epoch. The two original cells reproduced S15 weights and training histories exactly across all 24 checkpoints. Every control prediction parameter matched. We reused 3,780 S15 scores and computed 3,024 additional scores. The resulting 6,804 scores repeat 378 object-horizon pairs across methods and seeds.

## Guarded forecasts

Median 3D disagreement in km with a later catalogue estimate. The guard retains the physical fallback on rejected history fits. Ensemble parameters are averaged before propagation. The S13 reference uses fewer training objects and updates and is outside the crossed comparison.

| Optimizer / normalization | Day 1 (84) | Day 3 (98) | Day 7 (91) | Day 30 (105) |
|---|---:|---:|---:|---:|
| Guarded S13 | 4.09 | 8.62 | 23.68 | 176.77 |
| MM | 4.13 | 7.88 | 22.89 | 191.96 |
| ML | 4.05 | 8.00 | 23.58 | 196.31 |
| LM, planned candidate | 4.52 | 9.46 | 23.35 | 200.71 |
| LL | 4.43 | 9.33 | 24.83 | 210.42 |

### Paired contrasts

| Effect on median | Day 3, km [97.5% interval] | Day 30, exploratory |
|---|---:|---:|
| Low vs matched optimizer population, averaged over scaling | +1.454 [−1.646, +2.398] | +11.43 km |
| Low vs matched normalization, averaged over populations | −0.005 [−0.382, +0.626] | +7.03 km |

At day 3 switching from matched to low normalization changed the median by −0.131 km with low training and +0.121 km with matched training. Opposing changes cancel in the average. The interaction was −0.253 km (exploratory 95% interval −0.701 to +0.900). At day 30 the corresponding scaling changes were +9.71 and +4.35 km. A small average at one horizon cannot rule out scaling effects elsewhere.

All intervals use 10,000 paired within-parent draws, seed 1616. Resampling preserves the two parent counts and uses the same object indices across cells. These are contrasts of pooled medians conditional on the trained models and available targets. One collision and two seeds cannot establish event-level generalization. Other source differences, including eccentricity, weather and cadence, remain entangled with altitude.

### Candidate decision and extremes

LM minus MM at day 3 was +1.58 km [−1.62, +2.28] at 95%, with 33 wins, two ties and 63 losses. Mean / p90 increased from 52.62 / 63.46 to 53.31 / 66.44 km. Cosmos 2251 improved from 6.04 to 4.49 km median while Iridium worsened from 12.97 to 15.89 km. The five below-445 km matches changed from 155.21 to 154.38 km. These few cases provide limited evidence.

At day 30 LM minus MM was +8.75 km [−20.23, +47.50]. Mean / p90 increased from 1,296 / 3,248 to 1,307 / 3,303 km. The largest regression was +191.86 km on 35823. All four guarded cells retained one 20,000 km penalty and four completed misses over 10,000 km. There were no guarded failures at shorter horizons. LM unguarded seed medians ranged from 8.42 to 10.95 km at day 3 and 185.35 to 221.20 km at day 30. The planned candidate did not meet the accuracy or tail criteria.

## Why count gradients?

Every run supplied 576 nonzero trajectory gradients from 588 target evaluations across six epochs. Only 56 of 57 scheduled fragments contributed a nonzero trajectory gradient. Low arms repeatedly lost day-3 targets on 29716 and 31454 near the lower domain boundary. Matched arms lost both targets on 30457 near the upper boundary. Failed targets keep their score penalty. They can still incur the parameter regularizer. The area clamp was active on 18–77 evaluations per run, so a usable state gradient need not imply a usable area gradient.

The largest per-target gradient norms in low arms ranged from 111 to 329, compared with 9.8 to 10.9 in matched arms. These derivatives are with respect to dimensionless physical correction outputs before averaging and regularization. They are distinct from gradients of network weights. The biggest low-arm entries were driven by area sensitivity. For example, fragment 30615 at day 3 produced derivatives of +328.72 and −327.95 in seed 12 under LL and LM. Each low-arm epoch had at least one batch exceeding the weight gradient clipping threshold. This does not establish that a particular target caused a generalization loss.

A post hoc replay reconstructed the largest gradient in each run from the preceding checkpoint and deterministic batches. With a centered difference step of 0.00001 in normalized area (0.0000004 m²/kg), the maximum relative error across the eight area derivatives was below 0.0012%. At step 0.001 it approached 3%. Local derivative agreement supports testing how individual fragments influence the optimization.

## Reproduction

Use the environment in [TASKS.md](TASKS.md) and retain the S15 data, exclusions, checkpoints and scores. Run python -m with the modules below in order.

~~~text
research.s16_train
research.s16_score
research.s16_report
research.s16_peaks
~~~

Under results/s16-v1 the fit directory contains normalization statistics, 48 optimizer checkpoints, per-epoch target traces and frozen choices. The score directory stores combined results and new per-object outputs. See report/{summary,effects,gradients,changes}.csv, report/decision.json and peaks/verification.csv. S15 training additions remain excluded from future validation.

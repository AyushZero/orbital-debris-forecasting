# S13 | Training on Fengyun and forecasting the 2009 collision

**The short joint model reduced the 30-day median from 228.64 to 176.77 km on 105 fragments.** This exploratory difference of −51.87 km had a paired 97.5% interval of [−122.03, +19.17]. Neither planned comparison passed the [advance rule](S13_PROTOCOL.md). Keep the coupled reference and preserve the fresh reserve.

## What changed since S12

All 12 networks started from random weights. Only the 41 Fengyun prefixes determined normalization. The 35 fragments with day 1 or 3 targets supplied 61 short-schedule labels. Adding day 7 supplied 29 further labels on the same objects. The last short and long targets were June 1 and June 6, 2007 respectively. The last normalization origin was October 2, 2007. The earliest held origin was March 3, 2009. Masking all held features left the normalization unchanged and reproduced training outputs for short joint seed 12 within 1e-12.

Both collision parents were excluded together from optimization. The 52 Iridium and 53 Cosmos 2251 fragments represent one collision. Earlier experiments used these objects for development, including S12 training or validation. This is a chronological refit on one event pair. It cannot establish independent replication.

The [S12 encoder and physical model](S12_RESULTS.md) used a common 14-day prefix, 60 s free propagation and completed-day weather persistence. Each schedule trained joint, state-only and area-only corrections with seeds 12 and 13 for six epochs, 18 updates per run. The schedules have equal optimizer budgets but different integration costs and loss targets. The final physical parameters were averaged across seeds before integration. All 72 optimizer checkpoints are saved. No training integrations failed.

## Results

Median 3D discrepancy from subsequent catalogue fits in km. Counts reflect matches within ±0.5, ±1, ±0.5 and ±1 days. Missing labels were not replaced. The historical S04 sample already required 30-day coverage. All 6,300 scores include repeated methods and seed forecasts on 378 object-horizon pairs.

| Initialization | Day 1 (84) | Day 3 (98) | Day 7 (91) | Day 30 (105) |
|---|---:|---:|---:|---:|
| Fixed 0.08 | 5.88 | 17.33 | 51.58 | 450.34 |
| Coupled physical fit | 4.50 | 9.79 | 24.86 | 228.64 |
| Short joint | 4.09 | 8.62 | 23.68 | 176.77 |
| Short state | 4.09 | 8.75 | 25.90 | 216.80 |
| Short area | 4.46 | 9.65 | 23.71 | 197.90 |
| Long joint | 4.25 | 8.81 | 24.54 | 179.58 |
| Long state | 4.23 | 8.86 | 26.02 | 219.67 |
| Long area | 4.46 | 9.65 | 23.38 | 197.90 |

| Planned comparison | Median change km [97.5% interval] | Wins / ties / losses | Reference → candidate p90 km |
|---|---:|---:|---:|
| Short joint vs coupled, day 3 | −1.17 [−2.26, +0.45] | 68 / 0 / 30 | 66.42 → 63.90 |
| Long vs short joint, day 7 | +0.86 [−0.44, +1.14] | 23 / 0 / 68 | 165.42 → 166.23 |

We resampled paired objects within each parent 10,000 times, seed 1313, taking pooled medians. The intervals use Bonferroni adjustment for two planned contrasts. Both upper limits exceed zero. Adding day 7 also increased day-7 p90. Other analyses are exploratory. These intervals condition on observed targets, the fitted ensemble and shared event conditions. They omit retraining and event variation.

At day 3, short joint seed medians were 9.49 and 7.59 km. At day 7 they were 25.72 and 20.66 km, straddling the coupled median. For long joint they were 26.30 and 20.96 km. No individual seed was chosen for the 30-day analysis.

At day 30 short joint won 73, tied once and lost 31 times against coupled. The p90 declined from 3,288.21 to 2,607.48 km. Median absolute transverse error among successes fell from 212.07 to 174.06 km. Each method incurred a 20,000 km penalty for 34444. Coupled and short joint each also had four completed errors above 10,000 km. Excluding the largest gain (34336) reduced the median advantage to 37.21 km. No failed trajectory was removed. A solver exit is not evidence of physical re-entry.

## Transfer failures

At day 3 the Cosmos 2251 median increased from 4.37 to 5.11 km and Iridium improved from 15.46 to 13.90 km. At day 30 both medians improved, from 133.41 to 127.49 km and from 393.55 to 362.75 km respectively. Changes in a pooled median need not equal the average of subgroup changes.

Despite more wins, day-3 mean error increased from 53.28 to 69.65 km. All 35 gradient contributors had valid coupled fits. The collision panel contained three phase rejections and one sparse fit. On the 96 valid day-3 fits the mean fell from 22.07 to 20.80 km. Both matched phase rejections worsened sharply.

A post hoc replay separated the output components of the same short joint network. Each entry is day-3 error in km. These differ from the independently trained single-head ablations.

| Fragment | Coupled fallback | State correction only | Area correction only | Both |
|---|---:|---:|---:|---:|
| 33788 | 506.56 | 508.83 | 769.28 | 771.58 |
| 34444 | 2,596.69 | 2,600.78 | 4,053.23 | 4,057.47 |

In both cases the predicted area increased from 0.08 to about 0.10 m²/kg. That change accounted for most of the added discrepancy under the model. This does not identify the physical area. Earlier mixed-event training improved 33788 in S12, illustrating the sensitivity to training population.

Keeping the physical fallback unchanged whenever its fit was rejected yielded a day-3 mean of 52.04 km and left the joint median unchanged. This policy was examined after scoring and has no confirmatory status. It cannot rescue either primary test.

## Reproduction

Use the environment in [TASKS.md](TASKS.md) and the sealed S12 data. Run python -m with each module in order.

~~~text
research.s13_train
research.s13_score
research.s13_report
research.s13_audit
~~~

Local results/s13-v1 contains fit/chronology.json, fit/split.csv, fit/history.csv, per-model checkpoints and choices, score/coverage.csv, score/individual.csv, report/{summary,paired,changes}.csv, report/decision.json and audit/{support,crossed,sensitivity}.csv. The audit is diagnostic only.

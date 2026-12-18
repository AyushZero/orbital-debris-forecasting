# S15 | Expanding the training population at low altitude

**The low-perigee expansion failed the [advance criterion](S15_PROTOCOL.md).** Its day-3 median exceeded the matched expansion by 1.45 km (paired 95% interval −1.62 to +2.31 km). Keep the guarded S13 network as a development comparator and coupled physics as the reference. No fresh event was opened.

## Source audit

Both local 2007 and 2008 annual CSVs matched their recorded SHA-256 digests. Of 2,375 Fengyun tracks, 1,866 had an eligible prefix and 1,578 had a day-1 or day-3 match before 2009. Outside the S10 exclusion list 1,393 were eligible, including 22 below 350 km and nine below 300 km at the last prefix state. The source did not require a 30-day match. Historic membership was checked against the S10 list and S12 split. All 44 additions are now training-only. They cannot serve as unused validation fragments.

We paired each of the 22 low-perigee objects with a distinct control in the 445–870 km range, matching available horizons and prioritizing similar prefix observation counts and dates. The additional groups both had a median of 19 observations. Median osculating perigee was 314 versus 715 km. Seven low cases failed the phase check and one was sparse. Controls included one phase rejection, one sparse fit and one domain rejection. Failed fits retained the raw start and area prior.

Each arm retains S13's 41 source prefixes and adds 22. Normalization uses the 63 source histories in that arm. Each run has 57 scheduled training fragments and 98 targets per epoch. The latest training labels were February 1, 2008 for the low arm and October 10, 2007 for controls. The first collision origin was March 3, 2009. This compares populations and their normalization jointly. Other orbital and weather differences remain.

## Chronological development comparison

Four networks trained from scratch at seeds 12 and 13 using S13 short training, six epochs and 24 updates each. Final parameters were averaged before propagation. The guarded models retain the physical fallback on rejected fits. Values below are median 3D discrepancies in kilometres against subsequent catalogue fits. All 105 collision objects were previously studied. Counts depend on the available target epochs.

| Method | Day 1 (84) | Day 3 (98) | Day 7 (91) | Day 30 (105) |
|---|---:|---:|---:|---:|
| Coupled physical fit | 4.50 | 9.79 | 24.86 | 228.64 |
| Guarded S13 | 4.09 | 8.62 | 23.68 | 176.77 |
| Matched expansion | 4.13 | 7.88 | 22.89 | 191.96 |
| Low-perigee expansion | 4.43 | 9.33 | 24.83 | 210.42 |

At day 3 the low arm won 27, tied two and lost 69 comparisons with matched controls. Mean / p90 rose from 52.62 / 63.46 km to 53.41 / 66.05 km. At day 30 the median difference was +18.46 km [−13.50, +53.76], with 28 wins, four ties and 73 losses. Mean / p90 rose from 1,296 / 3,248 km to 1,318 / 3,350 km. Both arms had one 20,000 km domain penalty and four successful misses above 10,000 km at day 30. The guarded S13 reference also had one penalty and four such misses. There were no shorter-horizon exits on the guarded panel.

Intervals use 10,000 paired within-parent resamples, seed 1515. They condition on the two fitted seeds, available labels and shared event. They do not measure event-level uncertainty. The matched arm's lower day-3 point estimate does not establish superiority over S13. Its day-30 median was higher.

## Failure and sensitivity checks

- The day-3 median improved for Cosmos 2251 (matched 6.04 to low 4.39 km) and worsened for Iridium (12.97 to 15.96 km). In the below-445 km group it changed from 155 to 158 km at day 3 (five matches) and 5,289 to 5,423 km at day 30 (six). These subsets are too small to conclude low-altitude performance improved.
- Without fallback, low-arm seed medians at day 3 were 11.02 and 8.64 km versus 8.25 and 7.41 km for matched seeds. Allowing corrections on phase-rejected starts reduced the day-3 errors of 33788 and 34444 from 507 and 2,597 km under raw fallback to 356 and 1,701 km in the low ensemble. At day 30 the first worsened from 6,419 to 12,764 km and the second still failed. Keep these exploratory observations separate from guarded scores.
- Each arm incurred 24 failed training target evaluations over both seeds and six epochs. The failure penalty has zero trajectory gradient. A replay of final checkpoints located day-3 exits near the 120 km floor for 29716 and 31454. Matched control 30457 exited near the 2,100 km upper boundary before both targets. Equal penalty counts therefore mask different failure modes. These solver boundaries do not establish actual re-entry.

## Reproduction and next decision

Use the environment in [TASKS.md](TASKS.md). Run python -m with each module in order.

~~~text
research.s15_audit
research.s15_data
research.s15_train
research.s15_score
research.s15_report
~~~

Local results/s15-v1 contains audit-v2 for the completed inventory, data/selection.csv and data/blocked.json for the new exclusions, fit for optimizer and model checkpoints, score for frozen choices and individual predictions, and report for estimates, intervals, failure replay and decision. The first audit stopped on JSON serialization. Its coverage CSV and the corrected run were byte-identical.

The real historical sample supported a training comparison without synthetic substitution. Its held low-altitude coverage remains limited. Next separate the effects of changing the normalizer and changing the optimization sample. Continue to defer fresh evaluation. Independent physical parameter recovery, early real breakup tracking and relative-state uncertainty remain unresolved.

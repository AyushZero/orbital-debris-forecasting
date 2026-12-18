# S08 | How much does an individual drag correction add?

**No 30-day comparison established an advantage for individual over shared corrections.** The clearest positive result was at seven days on the 2024 CZ-6A event. At 30 days, the conclusion depended on whether previous histories were available. The new low-altitude event exposed large errors and frequent integration failures.

## Design

The [development protocol](S08_PROTOCOL.md) replaced random folds with chronological prediction. We trained five Deep Sets selectors on the 41 Fengyun training objects and predicted both 2009 parents together. Their 105 development histories were previously inspected. For 2019 and 2024 we used the five S04 selectors trained on all 146 earlier histories. No training target followed a forecast origin. These are retrospective tests with immediate availability assumed for catalogue records.

The selector assigns an initial effective area per mass to each fragment. The **individual** method jointly estimates phase, semilatus rectum and relative area from its own 14-day prefix. The **shared** method uses the median relative correction from other same-cloud prefixes completed by the origin. It then solves for phase and semilatus rectum conditional on that ratio. Both methods use the same learned starting areas, linearization and regularization. The shared quantity is a multiplier. The resulting absolute areas can still differ.

At least three prior usable histories are required. Until then, shared uses ratio one and can still fit the state. Donor selection uses the end of the full 14-day window, excluding self, later histories and unsuccessful estimates. No future label is required of fresh donors. The supported subset requires both an admissible fit and three donors. Sparse, out-of-domain or phase-ambiguous histories revert to the unmodified start. The neutral comparator starts all coupled fits at 0.08 m²/kg with the same relative constraints. This changes attainable absolute bounds and the linearization point, limiting attribution to the neural network.

## Sampling failure and correction

The [first replication](S08B_PROTOCOL.md) chose the first remaining prefix-eligible IDs in the same hash order as earlier work. Earlier studies had preferentially taken matched objects. The [rank audit](results/s08-v1/rank/coverage.csv) found that among the first 176 eligible Iridium histories, all 141 with 30-day matches had already been excluded. The same happened to all 87 matches in the first 125 Cosmos 2251 histories. The remaining first 32 per cloud yielded **zero** 30-day matches and only 17 seven-day matches. The original primary replication is unscorable.

We retained the result, froze a [supplement](S08_SUPPLEMENT.md), excluded the original panels, and used a separate hash ordering without inspecting future label availability for selection. The 2009 supplement used 48 histories per cloud. The 2024 event had two disjoint samples of 64. These are exploratory replications within previously studied events. The two parents in 2009 share a collision. We did not pool samples.

## Thirty-day catalogue discrepancies

Distances in kilometres. The 2009 figures average the two within-cloud medians equally. Other panels report the event median. Failures remain at 20000 km. The last column gives the paired 95% percentile interval for individual minus shared, using 10000 within-cloud draws.

| Panel | Matched / selected | Fixed | Selector | State only | Individual | Shared | Pooled | Neutral | Difference [95% interval] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2009 development | 105/105 | 544 | 355 | 275 | 272 | 284 | 286 | 263 | −12 [−128, 57] |
| 2009 original | 0/64 | — | — | — | — | — | — | — | unavailable |
| 2009 supplement | 70/96 | 490 | 284 | 285 | 234 | 323 | 264 | 253 | −89 [−180, 56] |
| CZ-6A original | 51/64 | 1429 | 6338 | 6562 | 1005 | 1717 | 1408 | 1182 | −712 [−2270, 699] |
| CZ-6A supplement | 53/64 | 1862 | 7513 | 7720 | 1407 | 1654 | 1426 | 1634 | −247 [−1492, 1098] |
| MICROSAT-R strict | 61/89 | 9844 | 11511 | 11303 | 12617 | 11256 | 8863 | 12578 | +1361 [−563, 3572] |
| MICROSAT-R inclusive | 63/92 | 9080 | 12040 | 12105 | 11649 | 10619 | 10328 | 12241 | +1030 [−2419, 2536] |

The pooled variant takes the geometric midpoint of shared and individual ratios. Its lower point estimate in the strict 2019 panel did not recur in the inclusive panel against fixed drag. All seven variants use the same numerical forces, weather and target epoch for a given comparison.

### What changes with prior information?

* In the reordered 2009 sample, individual won 37, tied 14 and lost 19. Its p90 was 3172 km versus 3269 km shared, with no failures. The 58 supported comparisons gave a median difference of −88 km [−176, 68]. The neutral comparison gave −19 [−43, 54] on all matches. Evidence for the learned initialization itself is limited.
* In the first CZ-6A sample, individual won 25 and lost 26. Among the 41 supported objects it had a **higher** median of 1811 km versus 1133 km shared. The difference was +678 [−516, 1765]. The same reversal recurred for the 38 supported objects in the supplement, 1532 versus 1189 km, +343 [−740, 1627]. The supported subset differs in timing and fit quality. These data cannot isolate a causal effect of donor count.
* At seven days the first CZ-6A sample had 57 matches. Individual versus shared was 56.5 versus 203.6 km, a difference of −147 [−201, −50]. The supplement had 55 matches, 75.7 versus 150.5 km, −75 [−177, −21]. Resampling the seven origin weeks gave [−223, −36] and [−270, +4], respectively. This weaker second interval and common atmospheric exposure limit the evidence. Week and object resampling both condition on the fitted donor pool. No multiplicity adjustment applies to secondary comparisons.
* All 30-day errors measure separation from a later catalogue fit. Large errors can reflect phase wrapping. Neither a lower median nor a fitted drag scale establishes physical recovery or useful conjunction accuracy.

## Independent low-altitude test

[NASA's breakup history](https://ntrs.nasa.gov/api/citations/20220019160/downloads/HOOSF_16e_all_for_STRIVES.pdf#page=590) records the MICROSAT-R event on 27 March 2019 at about 285 km altitude. The [protocol](S08B_PROTOCOL.md) uses the first 240 days of the 2019 archive. Of 129 SATCAT members, 120 had retained strict tracks. Only 89 qualified for the prefix, 69 had a seven-day target and 61 had a 30-day target. The missing cases cannot be assumed to have decayed. This sample is conditional on tracking and survival to a match.

The strict importer stopped on records with 68 columns per line. We kept the partial import and reran with explicit rejection accounting. Out of 19040 candidate pairs, 4927 lacked the final checksum column. Only 367 shared an epoch with a full-length record. In a separate sensitivity run we admitted those complete orbital fields without manufacturing checksums, retaining full-length rows first when available. This changed 33 origin entries (including changes to availability). The alternative archive supplied 124 tracks, 92 eligible prefixes and 63 thirty-day matches. It is the same event with different input coverage.

All 61 strict 30-day comparisons had origin perigee below 500 km. Of the 89 prefixes, 49 exceeded the reverse phase cutoff, two were sparse and one failed in the integration domain. Only 19 of 61 matches supported a comparison with three donors and an admissible fit. On those 19, individual minus shared was +1303 km [−3137, 6990]. On all 61 there were 13 wins, 31 ties and 17 losses. Individual had 11 integration failures plus 26 successful errors above 10000 km. Shared had 12 failures and 21 such extremes. The fixed model had five failures. The inclusive analysis retained the unfavorable direction on all matched objects but its supported contrast reversed. The estimators are unreliable here.

A [post hoc weather diagnostic](results/s08-v1/weather/summary.csv) held the parameters fixed on the 61 original comparisons and used recorded future weather. The individual median decreased to 11330 km from 12617. All eleven original failures persisted and one new failure occurred. This uses information unavailable to an actual forecaster. Weather persistence alone cannot explain the failures.

The [independent integration replay](results/s08-v1/failures/replay.csv) reproduced all 11 failures at both 60 and 30 s. At 30 s, ten trajectories last sampled at 120.35–121.73 km between days 12.2 and 27.7. The exception, 44154, reached 2096.8 km after 39 minutes, near the 2100 km upper boundary. Nine failed histories had exceeded the angular fit cutoff, one was outside the reverse model domain, and only one received a usable coupled update. These are simulated domain exits. They do not establish actual reentry.

## Reproduction and checkpoints

Use local Python 3.11, PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run the following from the project root. The strict legacy attempt stopped on the short records. Use the checked importer below for the completed analysis. Existing successful checkpoints are verified or reused.

~~~powershell
python -m research.s08_fit dev
python -m research.s08_prefix dev
python -m research.s08_score dev
python -m research.s08_report dev
python -m research.s08_import
python -m research.s08_lengths
python -m research.s08_run collision
python -m research.s08_run transfer
python -m research.s08_rank
python -m research.s08_extra strict
python -m research.s08_extra inclusive
python -m research.s08_reordered
python -m research.s08_extra repeat2024
python -m research.s08_failures
python -m research.s08_weather
python -m research.s08_check
python -m pytest -q tests
~~~

[Coverage](results/s08-v1/checks/coverage.csv) · [Summary](results/s08-v1/checks/summary.csv) · [Paired uncertainty](results/s08-v1/checks/pairs.csv) · [Chronology audit](results/s08-v1/checks/audit.csv) · [Short records](results/s08-v1/micro_checked/rejected.csv) · [Archive changes](results/s08-v1/micro_inclusive/changes.csv)

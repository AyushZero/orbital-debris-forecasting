# S11 | Can earlier observations identify a bad final state?

**Keep the S10 coupled fit.** The rule for conditionally replacing the final semilatus rectum worked on isolated synthetic errors. In 146 catalogue histories it triggered once and worsened that forecast. It failed the [predeclared rule](S11_PROTOCOL.md). No fresh targets were opened.

## Development results

We held out the same prefix tails as S10 (median 2.48 days). The reference estimates phase, semilatus rectum p and effective area together. We also fit the earlier observations without the last one and propagated that estimate to the common origin. Both fits use weather through the previous completed day. A sparse earlier fit starts from the preceding observation at 0.08 m²/kg. A missing bridge falls back to coupled. All methods forecast freely with 60 s integration and persistent weather.

The prior uses the entire earlier prediction. The splice takes its p and area while retaining the other observed orbital elements. The guard uses the splice only for a large p discrepancy with limited accompanying phase drift. The switch uses the prior under the same conditions. The two conditional methods require up to eight reverse passes and a forward bridge, compared with four reverse passes for coupled. Coupled and prior each need at most one four-pass fit on their own. All methods share the same forecast budget.

| Method | Median km | p90 km | Maximum km | Wins / ties / losses vs coupled |
|---|---:|---:|---:|---:|
| Coupled | 7.532 | 65.65 | 1,402.45 | Reference |
| Prior | 9.965 | 85.58 | 943.80 | 13 / 1 / 132 |
| Splice | 7.313 | 80.39 | 933.65 | 67 / 1 / 78 |
| Guard | 7.532 | 69.22 | 1,402.45 | 0 / 145 / 1 |
| Switch | 7.532 | 67.81 | 1,402.45 | 0 / 145 / 1 |

All 730 development forecasts completed. Coupled reproduced the S10 reference. The primary guard minus coupled median difference was 0 km [0, 0] over 10,000 paired within-cloud bootstrap draws (seed 1111). With one changed object the median is insensitive to the change. This interval cannot establish equivalence or characterize future triggers. The p90 increased 3.57 km. Exploratory median differences were +2.43 km [1.15, 4.94] for prior and −0.22 km [−1.62, 2.28] for splice. These are repeated training histories with catalogue targets, shared events and variable horizons.

The guard left 129 histories unchanged for small p discrepancies, six for phase drift, six for cadence, three for fit status and one for no preceding observation. Implementation required an accepted full fit. The only sparse full case reaching that check, 31732, also had a 6.43 m discrepancy below the 120 m threshold. Thus that additional restriction did not change any forecast. Five sparse and two phase-rejected full fits retained the S10 fallback. Among 36 cases with three active constraints the guard median rose from 31.67 to 35.32 km.

## Two diagnostic replays

- **29908** triggered after a 0.509-day gap. The earlier prediction differed by 233 m in p and 4.75 km in phase arc, below the 7.67 km drift threshold. The discrepancy grew from 17.29 to 71.76 km. Both fitted areas equaled 0.20 m²/kg, so the change came from initialization.
- **36082** remained the worst miss. The 544.5 km phase discrepancy exceeded the 450.9 km threshold. Holding area at 0.20 m²/kg, the coupled, prior and splice starts missed by 1,402.45, 146.68 and 345.15 km. At 0.08 m²/kg the same starts missed by 1,396.77, 152.29 and 339.50 km. Starting state mattered much more here. The earlier fit had only three observations and used a raw fallback.

These cases were selected after scoring. They cannot justify changing the threshold or identifying an erroneous observation.

## Synthetic stress tests

We varied perigee and cadence, with 42 idealized histories and 210 successful three-day forecasts. The same force model generated and propagated the controls. Injected errors were isolated and larger than the correction bounds.

| Scenario | Cases | Triggers | Coupled median km | Guard median km |
|---|---:|---:|---:|---:|
| Clean | 6 | 0 | <0.001 | <0.001 |
| Final p ±500 m | 12 | 12 | 196.664 | 0.0009 |
| Final phase ±10 km | 12 | 0 | 21.436 | 21.436 |
| Persistent drag change | 12 | 0 | 6.958 | 6.958 |

For drag changes, always replacing the full state raised the maximum discrepancy from 191 to 835 km. The guard avoided that failure here. Its success on synthetic p errors did not carry over to the catalogue sample. No noise distribution or error prevalence was learned.

## Reproduction

Use the research environment in [TASKS.md](TASKS.md). Run python -m with each entry in order.

~~~text
research.s11_origin synthetic
research.s11_origin dev
research.s11_report
research.s11_replay
~~~

Under results/s11-v1 the synthetic and dev folders contain per-object starts, scores and audits. Use report-v2 for summary.csv, changes.csv, paired.csv and decision.json. The original report folder retains only an incomplete input receipt from a field-name collision in aggregation. Scores and thresholds were unchanged. The two-case replay is under replay/individual.csv. Retain the S10 blocked IDs. No neural weights were updated.

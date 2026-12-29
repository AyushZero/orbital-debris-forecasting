# Chat 5 | Research, Odyssey and independent trajectory validation

## Resume here

This is the single handoff after [Chat 4](CHAT_04.md). The original research and Odyssey checkpoints follow the current summary. The consolidated HTML covers Chats 1–4 only. For commands, acceptance criteria and negative findings see [TASKS](../TASKS.md) and [BLACKBOARD](../BLACKBOARD.md), especially the last entries on precise trajectory validation.

**Current decision.** Keep the shared-timescale Neural ODE as the research candidate alongside regression, fitted physics and SGP4. Consistently beating SGP4 remains open. Preserve uninterrupted 30/90/180-day forecasts separately from refreshed screening. No new model was promoted. The latest full suite passed 457 tests. All 797 precise-transfer forecasts replayed exactly. No jobs are pending.

**Next research priority.** Check whether passive objects with independent precise orbits or satellite laser ranging overlap usable GP histories. Read the earlier ANDE and CHAMP range results first. Those are repeated range measurements with approximate station geometry. Avoid repeating those experiments without better evidence. No new event release is authorized.

**Boundaries.** Freeze R6.1 including the one amended evaluation of 2026-051. Keep 1988-078, 2026-128 and S22 sealed. Odyssey and Review 1 are parked. Preserve all results and failures. Maintain both logs. No Git, paper, report or title changes without explicit approval. Aim for the 28 February 2027 paper deadline. Batch related work, run short jobs locally and supply exact commands for jobs expected to take an hour or longer.

## Latest findings

### Independent trajectory validation

- Downloaded 264 ESA Swarm orbit archives covering 44 days. The fixed sample used 36 dates for Swarm A/B/C and 11 separate Sentinel-1A dates. Of 833 planned object and lead combinations, 797 had usable histories. Dynamic and kinematic solutions share GPS observations. Active spacecraft transfer does not validate debris performance.
- At 30 days the shared ODE beat SGP4 in 67/105 Swarm cases. Median errors were 447 vs 525 km, regression 475 km. The shared model won 49/103 at 180 days and had worse mean error. Large short-term errors coincided with abrupt mean-motion changes. No confirmed maneuver labels.
- Replacing near-epoch catalogue references with precise positions changed the model winner in 40/88 matched 12-hour cases. One catalogue pass estimated at 6.2 km had 60.8 km precise separation at that time.
- No 25 km positives in 1,296 fixed pair windows. An additional eight dates selected using the catalogue yielded 18 precise passes within 25 km and none within 5 km. At a 12-hour cutoff each model found all 15 supported passes. Three lacked recent histories. The experimental stale-element review recovered two and added two false alerts. Keep it separate. Selection prevents a general detection-rate claim.
- [Precise results](../results/precise-score-v1/summary.csv) · [Paired audit](../results/precise-audit-v1/paired.csv) · [Evidence inventory](../results/precise-evidence-v1.csv). The inventory verified 303 hashes. Repeated monthly summaries differed only by floating-point rounding.

### Propagation and collision screening

- On synchronized development windows, both fixed shared and SGP4 forecasts missed all 114 catalogue passes within 25 km at 180 days. Moving the matched SGP4 update cutoff from 24 to 12 hours before window center increased recovery from 1,033 to 1,128 of 1,266. The gain persisted with a later catalogue reference. Epoch availability is a historical assumption.
- At equal review workload the combined list added just three hits over SGP4. Retain receipt-aware rescreening, explicit age and coverage reporting and optional direct TCA verification for slow passages. See [screening results](../results/pass-score-v1/summary.csv) and [review comparison](../results/pass-audit-v1/reviews.csv).
- Injecting catalogue-relative errors into 349 controlled central crossings gave a 712 m median apparent miss. Controlled finite-window probability and covariance work remains distinct from operational collision probability. Neither true impact prediction nor physical breakup inversion is established.

### Differential decay, drag and survival

- Replayed Cosmos-1408 on original and synchronized clocks. Weekly observation updates change the forecast question. Rate corrections did not consistently improve uninterrupted positions. Geometry-dependent drag beat SGP4 in 7/8 day-180 median cells but failed the wider accuracy and false-exit checks.
- Separate sustained-rate uncertainty improved known-status Brier scores in 19/24 development cells, with material bias remaining. Shared atmospheric scenarios increased modeled synchronized Cosmos day-180 count standard deviation from about 10 to 108 fragments. Treat this as sensitivity only.
- External GRACE-A and Swarm-B checks showed systematic atmospheric overprediction in quiet conditions. All six 2018–20 Swarm-B exposure windows fell below the member range. Closed analog tuning. See [weather checksums](../results/common-evidence-sha256.csv) and [external scores](../results/transfer-track-v1/summary.csv).

### Odyssey after the integration checkpoint

Live Earth was implemented and tested from a fresh clone. The [hosted demo](https://odysseydemo.streamlit.app/) used the separate private AyushZero/odyssey-demo repository. The last recorded hosted tests passed signed out after the checked GP snapshot fallback and deployment fix at 396f5c4. The hosted app and repository have different access settings. Live Earth uses timestamped orbital elements and SGP4, with dated replay when direct retrieval fails. It does not provide live telemetry. Hosting status has not been rechecked during this handoff. Subsequent local research has not been integrated into the demo.

---

## Earlier research checkpoint | 27 December 2026

The following records the state before integration. Later work is summarized above.

**Handoff for Ayush and the next session · 27 December 2026.** This is a summary of decisions, evidence and remaining work. [Chat 4](CHAT_04.md) covers the earlier research and review planning. The earlier consolidated HTML covers Chats 1–4. Read the current entries in [TASKS.md](../TASKS.md) for actions and [BLACKBOARD.md](../BLACKBOARD.md) for interpretation. Older “research paused for Review 1” instructions are historical.

## 1. Research status before integration

Ayush set Review 1 aside until explicitly requested. The project still aims to deliver a paper-quality propagator, a tuned breakup model, collision prediction and a working simulator. Consistently beating SGP4 remains an unmet engineering objective. The latest request was to save this session. No integration work was started after the final comparison.

R1–R5, the R6 technical lock, one amended R6.1 evaluation and the final development-only attribution study are complete. **Freeze R6.1. Do not rerun, tune on it, replace it or open another population.** The shared-timescale Neural ODE remains the evaluated tracked-fragment candidate. Keep the regression, fitted physics and SGP4 as visible comparisons. There was no automatic promotion to a real-world operational predictor.

The recommended next major decision is how to integrate the existing research components into one simulator. The next session should address the whole workflow together. Avoid another chain of isolated tuning exercises or requests to approve routine steps.

## 2. What changed during the chat

1. Ayush requested a critical reconciliation of the proposal and the implementation before writing code. We separated four questions. Can we propagate observed fragments? Can we identify physical density and area? Can we reconstruct a breakup? Can we quantify encounter risk? Each requires different evidence.
2. We recorded a finite R1–R6 roadmap and pursued both the scientific question and the SGP4 engineering goal. Ayush supplied the Space-Track exports. The development cohorts remained distinct from the sealed populations.
3. After the diagnostic work, Ayush authorized the two R3 interventions, the R4 physical and cloud checks, and R5 uncertainty and encounter work in sequence. Negative tests were retained. No new architecture became a default.
4. We discussed model selection, locked the evaluation and obtained explicit permission for **2026-051 only**. The first attempt stopped at identity checks without predictions. Ayush approved the R6.1 exclusions before scoring. One amended evaluation was completed and frozen.
5. We reassessed the remaining claims, audited archived controls, and completed one authorized regression comparison using development data only. The result closes the planned hidden-layer attribution investigation. It leaves the broader engineering work open.

## 3. Development evidence and design

The four parents were Fengyun, Cosmos-1408, Iridium and Cosmos-2251. Both 2009 collision parents always belong to the same event fold. Original prefixes and synchronized event-day-120 histories were evaluated separately at 30, 90 and 180 days. The 16,102 matched object-horizons are repeated observations. Later catalogue fits mapped into TEME are reference positions with unknown fitting errors. Absolute accuracy would require independent tracking. Completed extremes and failed predictions remain visible.

| Phase | What was done and what survived scrutiny |
|---|---|
| [R1](../results/r12-v1/) | Reconciled 30 controls, screened archive coverage and audited previous exposure. The strongest existing controls differed by panel. No model established the target of six pooled wins and at least 20/24 parent wins. |
| [R2](../results/r12-v1/) | Diagnosed phase accumulation, atmospheric exposure, perigee and tracking loss. For original Cosmos-1408 at day 180, 588 of 1,658 eligible had matches. Among 1,070 missing, 1,010 had earlier catalogue decay dates under the R2 rule. Later atmospheric data improved inferred turns retrospectively. Future weather cannot enter a forecast. |
| [R3](../results/r3-v1/) | Completed 90 primary fits across six variants, three event folds and five seeds. Evolving exposure helped synchronized long horizons. Censored decay supervision missed the advancement criteria. Shuffling or removing companions did not establish incremental benefit. Keep original models and numerical convergence caveats. |
| [R4](../results/r4-v1/) | Tested 576 synthetic cases and 122 disjoint windows across five reference satellites. The learned area estimate shifted with density scale. On 109 matched windows cross-satellite calibration reduced median absolute log10 error from .149 to .065. Treat inferred A/m as effective. Joint cloud distance beat SGP4 in 5/12 common-mask comparisons. Only 5 of 5,143 original prefixes began in the first seven calendar days. Real breakup recovery remains unverified. |
| [R5](../results/r5-v1/coverage_aligned.csv) | Ran 24 correlated paths per object. A corrected integration grid reproduced all 16,102 R3 centers exactly. Use aligned files. Pooled adjusted coverage reached 75.8–78.6% at nominal 80%, but just 7/24 parent cells met the range. Adjusted radii lost all six pinball comparisons. Raw position energy improved in 5/6. No calibration promotion. |

The [12 NASA CARA fixtures](../results/r5-v1/cara.csv) verified the compatible circular encounter-plane integral. [Finite-window simulations](../results/r5-v1/controlled.json) agreed for the two interior encounters and exposed a large edge effect. ESA data measure changes in risk estimates, with sensitivity to radius and covariance orientation. They provide no observed collision labels tied to these debris forecasts.

## 4. The validation record

**Selection.** On the original 30-day development task the shared model achieved median 151.34 km versus SGP4 161.24 and fitted least squares 156.50. It beat SGP4 in all four original 30-day parent comparisons but none of the synchronized 30-day comparisons. Development used five seeds per excluded event. The authorized fresh deployment averaged the three ODE parameters across all 15 existing fits before propagation. The closed-form drag relaxation is shared in timescale across fragments within a fit. It does not measure atmospheric density.

**Lock.** [R6 v1](../results/r6-lock-v1/manifest.json) pinned code, dependencies, training IDs and weights. The 14-day cutoff starts at the first archived epoch. At least three distinct published observations spanning seven days are required. Forecast from the last available state through the gap to issue, without resets. Select the nearest later reference within ±1 day of the horizon. Use 20,000 km for failures. The primary 30-day test required at least 30 matches, negative differences of medians with upper paired 95% limits below zero against both controls, ≤5% p90 deterioration and no extra failures. Secondary horizons were descriptive.

**Amendment.** The authorized 2026-051 source matched its stored digest. V1 produced a receipt only. Fourteen IDs had an initial UNKNOWN type and two had conflicting C/D designations. [R6.1](../results/r6-lock-v1.1/manifest.json) excluded those 16 whole histories, with all other rules unchanged. Of 77 IDs, 61 remained, 48 had eligible histories, 33 matched at 30 days, 26 at 90 and none at 180. This is an amended, outcome-blind launch-family comparison subject to selection effects. A single physical breakup is unconfirmed.

| Median catalogue-position error, km | Shared ODE | Fitted physics | SGP4 | Atmospheric hybrid |
|---|---:|---:|---:|---:|
| 30 days | 1,079 | 1,527 | 2,616 | 4,118 |
| 90 days | 10,442 | 10,960 | 8,481 | 9,496 |

**[Frozen result](../results/r6-evaluation-v1.1/summary.json). The combined primary criterion failed.** At 30 days the shared model beat SGP4 on 21/33 fragments. Median error fell 58.8%, with a within-family bootstrap interval of −2,800 to −475 km for the difference of medians. Against fitted physics it won only 13/33. The interval ran from −1,237 to +613 km and p90 was 10.66% worse. At 90 days median error was 23.1% worse than SGP4. All four methods had zero propagation failures. Preserve the [completion record](../results/r6-evaluation-v1.1/complete.json) and original v1 receipt. No further validation event was opened.

## 5. What the final comparison settled

The archived audit found shared relaxation beat trained constant drag in 6/6 pooled comparisons and an untrained constant-rate rule in 3/6. No matched regression isolated the hidden layer. The untrained rule in cloud-memory-v1 and the fixed-area model in R12 are different controls.

The [matched comparison](../results/attribution-v1/summary.csv) replaced the hidden network with two affine endpoint logits. It retained the 11 features, bounded readout, learned global timescale, exact ODE, training IDs, normalization, full-batch loss and 50 updates. Five deterministic repetitions per fold produced identical regression weights. All 16,102 neural errors and validity flags were replayed. No R6.1 inputs or outcomes entered this study.

| Pooled medians in km, 30 / 90 / 180 days | Shared ODE | Regression |
|---|---|---|
| Original | 151 / 954 / 2,640 | 157 / 972 / 2,671 |
| Synchronized | 178 / 1,456 / 3,464 | 176 / 1,374 / 3,364 |

Each won 3/6 pooled, 12/24 parent and 9/18 event comparisons. All six descriptive bootstrap intervals included zero. Neither model failed to propagate. The shared model beat SGP4 in 16/24 parent comparisons, regression in 13/24. This provides no consistent evidence of added value from the hidden layer. It does not establish equivalence. The [group results](../results/attribution-v1/groups.csv), [checksums](../results/attribution-v1/checksums.json) and 364 passing tests are recorded. No new training requested.

## 6. Working agreements to carry forward

- Keep replies short and analytical. Give the result, its main limitation and the next decision. Batch authorized work and verification. Stop for major changes, necessary user input or explicit discussion checkpoints.
- Ayush wants completion as soon as practical. The previously stated paper deadline was 28 February 2027. Do not wait for scheduled phase dates. Review 1 stays parked until requested.
- Maintain both logs. Preserve models, datasets, results, historical failures and locks. No Git, paper, report or title updates without explicit permission.
- Fetch public data directly when needed. Supply exact Space-Track queries for account-only data. Run short jobs locally and give Ayush exact commands for jobs expected to take an hour or more.
- Keep 1988-078, 2026-128 and S22 closed. R6.1 is frozen. Use only authorized development and synthetic fixtures for integration. The latest action list and design recommendations are in the two root logs.

---

## Odyssey integration checkpoint | 28 December 2026

Historical release status and proposals below predate Live Earth and cloud deployment. See the current summary above and the [Odyssey guide](../Odyssey-Guide.md).

## Working system

From the repository root launch `.\Start-Odyssey.ps1` and open [Odyssey](http://127.0.0.1:8765/). The interface uses the supplied Odyssey.html design. The original reference and earlier models, results and negative findings remain intact. The simulator name has changed. The research title is unchanged.

- Tracked cloud uses the event-excluded shared-timescale Neural ODE, matched regression, fitted physics and SGP4. Numerical replay matched the stored errors for 4,945 synchronized development object-horizons across four models. This checks implementation agreement. Fresh installations use labeled artificial histories and real exported weights in the absence of authorized archives.
- Satellites is a controlled fleet. Manual breakup and impact start at the selected interpolated state. New bodies use Cartesian J2 and rotating drag with a fixed MSIS profile. Explosion and impact laws differ. Partial collisions can leave a remnant. Mass, momentum and kinetic energy constrain the modeled sample. The expected 11 cm–2 m yield and simulated count are separate. Earlier dispersion calibration hit the energy cap in 47/80 trials. Real ejection velocities remain unidentified.
- Choose **Play two-stage collision test** under Satellites. Both contacts are detected from trajectories. A third body is deliberately aimed at a sampled child. The fixture reaches contact at about 120 s and 420 s. A 50 m miss produces no breakup. The finite model excludes sibling contacts for ten minutes, limits automatic contacts to four and caps active bodies at 256. It does not establish a real cascade frequency.
- **Neural forecast · days 8–9** fits eight past simulated tracking arcs to WGS72 mean elements and compares five day-nine paths. In the 12-fragment diagnostic three exited early. Shared beat SGP4 on 3/9 survivors. Median discrepancies against numerical continuation were 2.26 km shared, 2.46 regression, 0.88 fitted physics and 2.64 SGP4. Two training folds clipped inclination for all nine. Keep the extrapolation warnings and avoid claims of consistent superiority.
- The separate encounter lab uses covariance and finite-window probability under controlled assumptions. All 12 NASA numerical cases passed. The encounter-plane approximation failed agreement near the window boundary. Catalogue risk remains uncalibrated.

## Reproduction and release boundary

The authorized pushes were research 1ee7245, initial integration 930f321, Odyssey redesign 8d70fea and selected-object events 92a69ef. The last push was tested in a fresh GitHub clone. The subsequent yield changes, automatic cascades and learned follow-up are local only. Do not assume a partner pulling main has those features.

The latest local suite passed 387 tests. All 23 portable simulator tests passed in isolation. Desktop and mobile browser checks covered automatic transitions and day-nine playback. See [full test log](../results/odyssey-ui/complete-events-01.log), [neural diagnostic](../results/odyssey-ui/followup-check-v1.json) and [second generation](../results/odyssey-ui/1798398829137/second-generation.png). Local result links require this workspace.

## Proposals at the integration checkpoint

Ayush asked about external simulators and showing current satellites. Both are proposals. No external adapter, live feed or new dataset was added. Suggested first comparison is the [ESA breakup implementation](https://github.com/esa/NASA-breakup-model-cpp) using matched physical inputs. [NASA GMAT](https://software.nasa.gov/software/GSC-19640-1) can independently propagate a matched initial state. [STK](https://help.agi.com/stk/12.10.0/Content/stk/importfiles-02.htm) can replay exported paths after conversion. Distinguish visual replay from independent prediction.

For a current-sky mode, use [CelesTrak GP](https://celestrak.org/NORAD/documentation/gp-data-formats.php) and SGP4 at current UTC. Show record epoch, fetch age and stale status. Keep the display separate from historical experiments, exclude protected populations, and allow hypothetical events only in labeled simulation copies. No claim of live telemetry or operational collision prediction.

## Standing instructions

Freeze R6.1. Keep 1988-078, 2026-128 and S22 closed. No Git, paper, report or project title changes without explicit authorization. Keep Review 1 parked. Paper deadline 28 February 2027. Preserve prior evidence, update both logs, run short jobs locally and supply exact commands for jobs expected to take at least one hour.

# Resume here | Physics-Informed Neural ODE Modeling Of Satellite Collision Debris

**[P3 Odyssey integration complete](#p3-odyssey-integration-complete)** | **[Current research decisions](#p1-completed--matched-cloud-attribution-decision)** · [Chat 5 handoff](progress/CHAT_05.md#resume-here) · [Odyssey guide](Odyssey-Guide.md). Use the final P1/P2 and P3 entries for current priorities. R6.1 frozen, reserves sealed. Review 1 parked. Paper deadline 28 February 2027.

## Historical priorities before Chat 5

**Active priority | Review 1 on 9 January 2027 • Paper due 28 February 2027**

Research is paused. Finish the submission package and manuscript from existing evidence. The February deadline supersedes the earlier 1 March draft and end-of-March readiness targets. Keep [deferred experiments](#after-the-first-review) parked through the paper deadline unless Ayush explicitly changes the plan. No new training series, model promotion or opening reserved events. Reproduction, error correction, rehearsal and the required sustainability measurement remain in scope.

[Evidence and claim limits](BLACKBOARD.md#review-1-and-paper-decisions) · [Review notes](FIRST_REVIEW.md) · [Local checklist](results/review1-prep/PLAN.md) · [Consolidated history](progress/CONSOLIDATED.html)

## First actions | 24–26 December

- [ ] Ayush and team — schedule the guide meeting now. Confirm the actual Review 0 objectives, members, epic ownership, register numbers, course, supervisor details and signed-form procedure. Resolve the template year conflict, Review 4 versus viva, the meaning of the February deadline and the proposed title wording with the guide.
- [ ] Assign one named owner and reviewer per item in Planner. Link evidence, due dates and acceptance criteria. Collect real daily OneNote entries and weekly guide records immediately. Record gaps honestly. No reconstructed conversations or fictitious attendance.
- [ ] Freeze the evidence for the paper. Use the 180-day A/m comparison as the central finding, both panels for SGP4 and separate cloud metrics. Agree a primary and backup venue with the guide. Verify scope, indexing, fees, deadlines, notification and presentation dates before recording any claim on the form.

## Review 1 submission checklist

All 13 items start open pending verification of the final submission version. Existing technical materials are inputs. Mark complete only after checking the file, owner and supporting evidence.

**By 28 December — project and process**

- [ ] 01. Product backlog. Export MS Planner epics, researcher stories, priorities and testable acceptance criteria tied to the approved objectives.
- [ ] 02. Sprint 1 plan. Show the actual one or two selected epics, owners, dated tasks and outcomes. Suggested focus is catalogue preparation and the fixed-area benchmark. Label later neural work as an extension.
- [ ] 03. Daily Scrum reports. Collect OneNote records for each working day, including completed work, next tasks and blockers. Continue through sprint close and retain weekly supervisor evidence.
- [ ] 04. Project Handbook. Complete the supplied template with project definition, team, division of work and real meeting history.
- [ ] 05. Validation form. Draft sections A–G with photos, 150–200 word abstract, gaps, five verified IEEE references, measurable objectives, architecture, SDG target, sustainability, venue and submission date. Keep open until team and guide signatures are obtained before Review 1.

**By 2 January — implementation evidence**

- [ ] 06. Architecture document. Complete HLD and LLD with legends. Trace catalogue and weather inputs through preparation, propagation and evaluation. Distinguish live computation from archived references.
- [ ] 07. Functional document. Map each implemented module to a story, inputs, units, processing, outputs, assumptions and failure handling.
- [ ] 08. Functional test workbook and results. Use the supplied columns for steps, expected versus actual output and status. Include sources, holdout design, missing targets, the 627-object demo, baseline errors and a failure case. Attach verification evidence.
- [ ] 09. Carbon test log. Complete the CodeCarbon procedure below or use the tool confirmed at Review 0. Attach the actual log and measurement notes.
- [ ] 10. Initial IEEE article. Audit the existing draft and prepare a separate review copy covering problem, related work, methodology, preliminary results and limitations. Check citations, author details and figures. This is distinct from the February manuscript.

**By 5 January — assemble the review**

- [ ] 11. Retrospective workbook. Collect each member’s feedback, what worked, what failed and concrete Sprint 2 actions with owners.
- [ ] 12. RRL declaration. Trace RRL 1 literature and problem, RRL 2 gap and hypothesis, RRL 3 design, and RRL 4 demonstrated objectives and results. Claim only supported levels.
- [ ] 13. Review PPT. Adapt the four-page handout. Add team, guide, gap, backlog, Scrum, architecture, functional flow, demo, test analysis, retrospective, RRL, paper and sustainability. Every member presents their own work.

## CodeCarbon trial | Review 1

- [ ] Confirm the Review 0 tool. If none was selected, propose CodeCarbon to the guide. Check installation, isolate dependencies and record the actual version. Use local logging without external upload. No installation or measurement is claimed here.
- [ ] Rehearse the local Fengyun benchmark from the project root. Use the existing environment and measure the real command `python results/review1-prep/demo.py`. Record whether startup, cached I/O and verification are included. Keep the neural extension separate. No retraining.
- [ ] Check hardware sensor support. For a short run, use repeated identical runs in one measured interval if needed. Save the raw emissions.csv, stdout, timestamp, run count, duration, energy in kWh, estimated kg CO2e, location or grid factor, hardware, tracking scope and missing or estimated components. Check values and units. Investigate zeros rather than declaring zero emissions.
- [ ] Link the evidence in the test workbook, validation form and PPT. Retain the setup for the Review 2 baseline. Do not infer emissions for earlier training from this demo.

## Final checks | 6–9 January

- [ ] Obtain signatures by 6 January if possible. Verify the 13 items against section 6 of the research instructions, register Research Day requirements separately, and check the department’s submission channel.
- [ ] Rehearse on the actual laptop with local caches, offline backup and individual speaking roles. Allow 5 minutes for the demo inside 20 minutes total. Prepare for questions on leakage, the two panels, Cosmos-1408 and uncertainty.
- [ ] By 8 January, back up the packet and demo outside ignored results folders. Verify files open on a second device. Bring the signed form, attend in person on 9 January and follow the dress code.

## Paper delivery | 10 January–28 February 2027

- [ ] 10–17 January. Record panel feedback, settle title and authorship with the guide, confirm target venue and freeze the main claim, tables and exclusions.
- [ ] 18–31 January. Complete methods, related work, reproducibility instructions, both benchmark panels and individual parent results. Verify references and data release permissions.
- [ ] 1–10 February. Finish the full manuscript including limitations, negative findings, uncertainty and comparisons with stronger controls. Send internally for supervisor and coauthor review.
- [ ] 11–20 February. Resolve feedback, audit every headline against the aggregate evidence and check venue formatting, page limits and submission requirements.
- [ ] 21–25 February. Final approval and file checks. Target delivery by 25 February for a three-day buffer. Advance these dates if the verified venue deadline is earlier.
- [ ] By 28 February. Deliver the required paper and retain evidence. Distinguish institutional delivery, venue submission, acceptance, presentation and indexed publication. External submission requires explicit authorization. Preserve time after submission for revisions and the eventual conference.

## Completion plan | closed at S25

S25 is the planned handoff. Keep this checklist current. A negative result requires diagnosis and a useful response where feasible. Preserve original scores. Address bugs, correctness risks and bounded improvements within their milestone. If an extension materially improves the usable project or resolves a blocking research issue, record the evidence, proposed change, acceptance test, remaining work and revised finish point here before adding it. Separate speculative ideas from required work. Never silently extend the roadmap.

- [x] S22 Frozen evaluation on unused fragments. Retain coupled physics as the comparison baseline and clearly flag the failed selector transfer and S13 regression. Do not reuse reserved outcomes for tuning.
- [x] S23 Breakup reconstruction. Check S05, implement a reusable common-epoch estimator, test interior release times, sparse tracking and contaminated measurements, document failures and verify a repeatable example.
- [x] S24 Encounter uncertainty. Extend S06 with a callable controlled relative-state uncertainty calculation, numerical checks and sensitivity to assumptions. Distinguish controlled geometry from operational risk.
- [x] S25 Working project and research handoff. Exercise a documented local workflow for propagation, breakup and encounter analysis, verify dependencies and example outputs, tests, reproducibility and citations. Fix material usability or correctness gaps. Reconcile all results including negatives in the paper and guide report. Finish when the example runs, claims match evidence and unresolved constraints are explicit.

Independent physical identification, early tracking, an unseen event and real encounter covariance validation require external evidence. Keep H work parked. No presentations, visual simulator, Planner changes, submission or Git publication without a separate request. Earlier entries are historical logs. This plan supersedes the earlier hard stop.

## Public GitHub release

- [x] GIT1 Verify GitHub identity, initialize main and confirm H26 receipts for 2023Ã¢â‚¬â€œ25.
- [x] GIT2 Reviewed code and linked results. Added GETTING_STARTED.md and tools for inspecting results and creating a separate run. Excluded raw archives, private draft, local logs with user paths, ESA event labels and model caches.
- [x] GIT3 Isolated source and report copy passed 83 tests with the existing Python 3.11 research environment. One Astropy cache warning. Verified summary reader, fresh workspace and refusal to overwrite. Reviewed 537 paths including provenance and checked report links.
- [x] GIT4 Created AyushZero/orbital-debris-forecasting. Verified PUBLIC visibility and main at 7f13bb1, with all 537 files matching the reviewed bytes. Future uploads must review changed files, including previously tracked results. Do not force-add whole directories.

## Instructions to the next agent

Read this file first. A request to continue follows the earliest unfinished item in the authorized phase. For execution, resume the latest open checkpoint in the log. E01 already has validated outputs. If asked only for further coding, work on the engineering items in E05Ã¢â‚¬â€œE09 using fixtures and leave earlier real-data checks visibly open. Keep original notes and data intact. Ignore old calendar deadlines. Never skip an unfinished step silently.

Before each bounded unit, record its ID, exact command, input location, tag, fold, seed and expected file below. Save partial files immediately. After each unit update status, evidence and the next command. On interruption inspect the last artifacts and rerun the identical command when appropriate. A checkpoint alone does not mean completion. Require complete.json and check the counts and logged failures. Mark a dependency blocked with its reason and work on independent items. Return to the earliest blocker first.

## Build record

- [x] 1 Reviewed all eight local sources by section, including Word tables. Project handoff sets scope, detailed planner sets data windows, CSV gives backlog, columns document supplies fields, long notes and survey provide research context. No independent full-paper review. Some review material referenced by the notes is absent.
- [x] 2 ARCHITECTURE.md and architecture.svg cover the question, diagram, assumptions, leakage controls and evaluation. Proposed 180-day endpoint retained. No fresh-event simulator promised.
- [x] 3 debris/prepare.py, audit.py and esa.py handle local CSV inputs, weather, SGP4, coordinate transforms, coverage counts and separate approximate risk check.
- [x] 4 debris/environment.py and model.py implement NRLMSIS 2.0 profiles, modified equinoctial dynamics, switchable core forces, shared g and Deep Sets. Provisional reference and orbit averaging remain research assumptions.
- [x] 5 debris/run.py, report.py and aggregate.py implement fixed, density, encoder and joint modes, cloud and event splits, optimizer checkpoints, daily forecast resume, paired metrics and five-seed summaries.
- [x] 6 README.md and requirements.txt saved. Local Python 3.11 with .deps. Eight tests passed via PowerShell `$env:PYTHONPATH='.deps'; python -m pytest -q tests`. One Astropy user cache permission warning, offline computation succeeded. Fixtures include a compressed 12-minute forecast, one-orbit J2 reference, OMM ingestion, no future weather, gradients, restart and scale ambiguity. No 30/90/180-day accuracy claim.

## Two-week execution queue

These are approximate effort blocks. Continue as soon as each dependency clears. Budget real compute after timing the pilot. Partner assignments remain open.

### Sprint A Ã‚Â· first 3 working days Ã‚Â· data and independent check

- [x] E01 Rechecked tests and local files. Team confirmed that access and exports are pending.
- [x] E02 Public downloads and checksums complete. GFZ audit and ESA results saved, including original and revised comparisons, exclusions and determinant checks. Combined radius and RTN alignment remain exploratory assumptions.
- [x] E03 Imported the supplied SATCAT and six yearly archives, audited four clouds, and saved results/space-track-flow.csv. Archive coverage ends in December 2022, about two weeks before the full Cosmos-1408 cap. No predeclared pilot label window reaches this boundary. Check the full-cohort issue before E09.

### Sprint B Ã‚Â· next 5 working days Ã‚Â· physics and identifiability

- [x] E04 Tracked checks cover all four clouds and step sizes 60, 30 and 15 s. Cosmos-2251 used one- and three-day labels due to sparse near-one-orbit fits. Results capture independent SGP4 reconstruction, density sampling, and runtime. Optional compiled forecast validated in results/compiled-validation.json. Profile peak memory during scaling.
- [x] E05 Ran the predeclared fixed-drag pilot under both weather scenarios and saved plots, counts and first-review notebook.
- [ ] E06 Completed two noisy recovery experiments and prefix least-squares diagnostic. The G anchor study added a three-satellite scale check. A calibrated NASA A/m prior and independent debris density validation remain open. Do not interpret the inferred A/m or density scale as measurements. Proceed with the pilot using its declared fixed reference.
- [x] E07 Density-only completed with 34 updates. Predeclared 30-day persistence gate failed on two pairs. Fixed median 7,811 km and density-only median 8,220 km. Preserved the raw predictions and paired fixed versus density summaries.

### Sprint C Ã‚Â· next 6 working days Ã‚Â· evaluation and handoff

- [x] E08 Encoder-only and joint completed 34 updates each. Saved comparison, force ablation, prefix-fit and SGP4 diagnostics, gradient-boosted residual and direct Transformer. The current short arcs restart from observations, so no learned continuity constraint applies. These are exploratory pilot comparisons.
- [x] E09 pilot replication completed for all five seeds, five folds and both weather settings in results/pilot-compiled-v1. Additional uncertainty calibration remains open separately.
- [ ] E10 Assemble review notebook, plots, method and limitations, update the required college Planner with team authorization, verify unresolved literature citations and draft the paper from actual outputs. Keep higher-order forces, SDE, CDE, conformal, fresh-event mode and console separate until core evidence supports them.

## Live execution log

- Use PYTHONPATH=.deps from Z:\Major. Current command and continuation are at the end of this log.
- Append new records at the end of this log with step, state, command, evidence, blocker and next action.
- E01 started. Command: set PYTHONPATH=.deps, run python -m pytest -q tests, inventory data/raw, data/clean and results. Expected evidence: test counts and file inventory.
- E01 local check complete: 8 tests passed, one Astropy offline cache warning. data/raw, data/clean and results were empty. Space-Track access and existing exports queried with team, pending confirmation. E02 independent downloads started via curl.exe with resumable .part files.
- E02 GFZ milestone: sandbox DNS failed, escalated curl succeeded. Raw SHA256 5EF58822031EDD6258308DC5D220B793B3C4E6499866CB3064A57DA904382AFD. results/gfz-audit.json records five unique study-window dates with flux sentinel -1 and valid geomagnetic fields. Next patch and test causal short-gap handling while ESA ZIP downloads.
- E01 complete: team confirmed no account access or exports yet. E03 real ingestion blocked on approved account and exports. User will handle login and asked for a local import command. Building annual-TLE importer during the E02 download.
- E03 local route saved in SPACE_TRACK.md and debris/import_spacetrack.py. Real SATCAT/annual archives pending. E04 fixture convergence started independently. Found and corrected latitude quadrature that sampled only the northern hemisphere.
- E04 bounded fixture command: with PYTHONPATH=.deps, run python -m debris.check_physics. Expected results/physics-fixture-*.json. Tracked-orbit checks remain blocked on E03.
- E02 archive complete, MD5 D19DC8875229F2F6893253C38ADDDC87 matches. Extracting only the nested competition training CSV and running python -m debris.esa data/raw/esa_train.csv. Expected results/esa.csv plus diagnostics.
- E02 first pass preserved as results/esa-first-pass.csv and esa-first-pass-audit.json. 7,151 pairs and 5,992 unresolved among 13,143 eligible; raw median 2.001 log10. Improved log-space quadrature rerun in progress.
- E04 fixture complete: results/physics-fixture-summary.json. At three days 60Ã¢â‚¬â€œ30 s difference 1.179 m, 30Ã¢â‚¬â€œ15 s 0.306 m; 60 s fixture took 12.7 seconds, excluding environment setup. Pointwise/profile NRLMSIS ratio over one orbit 0.452Ã¢â‚¬â€œ1.018 (median 0.745). This checks convergence and local density variation only. Tracked validation depends on E03. E05 blocked on E03; E06 drag-only synthetic check running.
- E02 complete: results/esa-audit.json covers all 13,143 eligible events, 11 events excluded by TCA and 8,330 references exactly at -30. Median absolute discrepancy above -30 is 0.465 log10; full raw median 168.354. GFZ five causal fills close all window gaps. Provenance and interpretation saved.
- E06 partial: python -m debris.check_identifiability saved results/identifiability-fixture.json. Five noisy restarts demonstrate unanchored scale ambiguity and converge to 1.372 with a known synthetic area/mass (truth 1.400). Candidate density anchor and NASA size-dependent prior documented. Full trajectory recovery, prefix least squares and real anchor remain open.
- Final local verification: 10 tests passed after annual importer, weather and log-space risk edits. E04 tracked checks and E05/E07Ã¢â‚¬â€œE09 depend on E03. E10 preliminary review evidence saved in EXECUTION_NOTES.md. No real orbit training or forecasts exist. Resume E03 after exports are staged.
- E03 resumed with user-provided SATCAT and six original yearly ZIPs in data/raw/space-track. Verified each ZIP lists one TLE text member. SATCAT preflight: 3,532 Fengyun, 1,806 Cosmos-1408, 1,714 Cosmos-2251, 656 Iridium, and 5 rows for review. Added support for the original tleYYYY.txt.zip names. Running $env:PYTHONPATH=".deps"; python -m debris.import_spacetrack. Expected yearly receipts, data/clean/index.json, counts.json and audit.json.
- E03 intermediate receipts saved for 2007, 2008, 2009 and 2010. Manual review of five SATCAT exceptions found rocket-body debris names (CZ-4B DEB and SL-8 DEB). These remain excluded from the spacecraft clouds. Ran a first independent Python-versus-compiled SGP4 check on a 2007 TLE; state differences after GCRS conversion were below 1e-8 m and 1e-8 m/s. Full tracked diagnostics wait on the clean index.
- E03 six annual receipts committed. Filtered 2,012,985 TLE rows in the predefined windows. 2022 scanner logged one unpaired line. Clean preparation and coverage audit running inside the same importer process. Next run python -m debris.import_report, then tracked validation.
- E03 first transform interrupted intentionally after committing all yearly receipts. Preserved partial tracks and SQLite at data/clean-partial-first-pass. Tested vectorized bounded coordinate transformation (10 tests passed). Resuming importer with cached yearly CSVs. Log: results/space-track-import-batched.log.
- E03 direct batched conversion preserved in data/clean-partial-direct after an intentional interruption. Validated Astropy 30-minute frame interpolation against 7,139 real staged states, max 0.000178 m and 6.58e-7 m/s. See results/frame-grid-validation.json. Running python -m debris.prepare --frame-grid, python -m debris.audit and python -m debris.import_report. Six yearly receipts already complete.
- E03 prep and audit succeeded. 1,791,978 clean states, 220,460 duplicates, 547 outside the final eligibility window, no SGP4 error rows. The separate flow report initially failed adding epoch strings to a Counter; fixed and rerunning only python -m debris.import_report. No preparation or archive replay needed.
- E03 complete for supplied archives. 5,896 usable tracks and 1,791,978 states. results/space-track-flow.csv and .json reconcile row counts and enumerate label coverage. Frame-grid saved output checked against direct samples from 85 tracks and 35,868 states. No required weather gaps. Twelve tests passed.
- Cosmos-1408 archive boundary documented in results/import-coverage-edge.json: no preselected pilot label windows reach Jan 2023; full cohort upper label windows do for 2 of 90-day and 19 of 180-day cases. Check coverage or add January 2023 records before full cohort reporting.
- E04 running python -m debris.check_tracked CLOUD for all four clouds in separate processes. Expected results/tracked-CLOUD-{60,30,15}s.json and tracked-CLOUD-summary.json. Compare pure Python SGP4 and direct Astropy to prepared states, track epoch differences and pointwise density along the first orbit.
- E04 Cosmos-2251 had no track with all three diagnostic targets at the declared tolerances. Keeping other clouds on the original rule. Running python -m debris.check_tracked cosmos2251 --days-only for near-one- and three-day labels. This affects only diagnostic selection.
- E04 complete: four results/tracked-*-summary.json reports. 60 vs 30 s discrepancy at about three days spans 0.45Ã¢â‚¬â€œ4.39 m; errors against later catalogue fits span about 9.6Ã¢â‚¬â€œ1,039 km. The compiled forward solver reproduced the reference within 2 micrometres across the diagnostics. Thirteen tests passed including learned-density parity. E05 running python -m debris.run --tag pilot --model fixed --fast --weather persistence observed. Fold cosmos1408, seed 0, 3 IDs per cloud.
- E05 fixed pilot complete for persistence and observed weather. Both modes scored 2, 1 and 1 tracks at 30, 90 and 180 days, with zero integration failures. Saved plots, CSVs and summaries in results/pilot/cosmos1408/seed0 and review notebook in research/first-review-pilot.ipynb. E06 running python -m research.trajectory_recovery for known-parameter and prefix comparisons.
- E06 completed synthetic trajectory recovery and real-prefix fit diagnostics. Known first fragment A/m recovers true 1.4 scale as 1.40002. Five alternative decompositions give the same fitted drag products. One of three effective real prefix fits hits its search bound. A physical calibration remains open and is unnecessary for the predeclared fixed-reference comparison.
- E07 running python -m debris.run --tag pilot --model density --fast --weather persistence observed. Same fold, seed, limit and solver as fixed. Expected checkpoint.pt, complete.json and two paired summaries. No changes to debris/*.py during this cohort, as module contents are hashed.
- E06 follow-up diagnostic: python -m research.prefix_forecast evaluates the prefix-only least-squares fits on the same held-out epochs, without modifying pilot fixed or density runs. Output results/pilot/cosmos1408/seed0/prefix-least-squares/summary.json.
- E06 held-out prefix comparator completed. Same two 30-day persistence pairs: median error increased by 1,777.4 km over fixed despite improved in-prefix fit. E07 first epoch finished with no failed integrations and checkpoint saved.
- E07 complete. Density finished 34 optimizer updates, no forecast domain failures, fair coverage of 2/1/1. Primary 30-day persistence median changed by +409.3 km, gate pilot_fail. Do not use the one observed-weather 180-day gain as evidence of general improvement. Preserved fixed-only and fixed-vs-density reports before E08.
- E08 primary variants started with python -m debris.run --tag pilot --model encoder --fast --weather persistence observed and the matching --model joint command. Both are exploratory after the failed E07 gate, with independent checkpoints. Expected model complete.json plus comparison reports. Keep test settings frozen.
- E08 research comparators: saved orbit-epoch SGP4 baseline results/pilot/cosmos1408/seed0/sgp4-comparator.json. Running python -m research.sequence_comparators for the gradient-boosted residual and direct Transformer. Same pilot training IDs and persistence forecasts; fits and per-horizon outputs saved separately.
- E08 force ablation running in a distinct tag: python -m debris.run --tag pilot-j2-drag --model fixed --fast --weather persistence observed --disable sun moon srp. Shared cohort, seed, solver, weather and step with fixed. Keeps existing pilot results untouched.
- E08 auxiliary comparators completed: SGP4, boosted residual, direct Transformer and J2+drag force ablation. Raw fits and summaries saved. Transformer radius check examines whether lower chord distance reflects a physically plausible orbit.
- E08 complete. Both hybrid variants made 34 updates with the same coverage and no domain failure. Persistence 30-day medians: fixed 7,811 km, density 8,220 km, encoder 8,448 km, joint 8,942 km. Later improvements have only one labelled object per horizon.
- E09 bounded baseline stage running: python -m research.run_grid --tag pilot --limit 3 --fast. Seeds: 0. Models: fixed. Folds: all four clouds plus both2009. Weather: persistence and observed. Queue checkpoint results/pilot/queue-fixed.json. Full multi-seed and learned-variant sweep remains separate.
- E09 first bounded stage complete. Verified all five fixed checkpoint markers and wrote results/pilot/fixed-seed0-grid.json. Persistence 30/90/180-day paired counts: Fengyun 2/2/3, Iridium 3/2/2, Cosmos-2251 3/3/3, Cosmos-1408 2/1/1, both2009 6/5/5. No fixed propagation failures in these cases.
- E09 next bounded learned task: from Z:\Major with PYTHONPATH=.deps run python -m debris.run --tag pilot --fold fengyun --seed 0 --limit 3 --model density --fast --weather persistence observed. Then report both weather modes under results/pilot/fengyun/seed0. Repeat one fold/seed/model at a time, recording counts and runtime. Existing learned runs took 6.4Ã¢â‚¬â€œ6.9 minutes on this CPU even at 3 objects per cloud. The complete 75 learned-job pilot-scale grid would be about eight serial hours at that observed pace. For a larger cohort, profile training and resolve how to handle the January 2023 coverage edge before freezing the final evaluation.
- Review evidence and demonstration notebook are ready at EXECUTION_NOTES.md and research/first-review-pilot.ipynb. College Planner and paper draft remain open; no external changes were made. No processes left running from this execution stage.
- E09 resumed. Running python -m debris.run --tag pilot --fold fengyun --seed 0 --limit 3 --model density --fast --weather persistence observed. Checkpoint in results/pilot/fengyun/seed0/density. Independent study validity checks in research/ during training.
- E09 broader evidence: python -m research.catalogue_reference on every imported track. Use the last prefix TLE and verify each reconstructed origin against the prepared state. Keep original Ã‚Â±1 day for 30/90/180, add diagnostic 1 and 7 days with Ã‚Â±6h/12h tolerances. Record failures and incomplete observation windows. Outputs results/catalogue-reference.
- E09 SGP4 verified 5,143 actual prefix origins. Raw 90-day mean clearly pathological; audit numerical and orbital-domain failures separately. E09 supplementary locked replication starts before inspecting outcomes: next 64 hash-ranked tracks per Fengyun and Cosmos-1408 excluding each original test trio, no filtering by labels, no retraining or parameter changes. Primary paired 30-day persistence endpoints. python -m research.extension cosmos1408 then fengyun. Object-level bootstrap describes sample variation conditional on each event.
- E09 complete-cohort SGP4 and separate endpoint-domain sensitivity saved. 4,202 usable 30-day reference scores, one SGP4 failure. The 90-day raw mean was dominated by extreme extrapolations. Keep both tables. Cosmos-1408 extension finished (51 pairs, 8 missing, 5 short prefixes), 34/51 improved over fixed. Research protocol records overlap with Camporeale (2026), controls, and unresolved review items.
- E09 Fengyun seed 0 density training and paired reports completed. Starting python -m research.extension fengyun with the previously declared 64-object selection. Draft and protocol are in PAPER_DRAFT.md and RESEARCH_PROTOCOL.md.
- E09 source-order audit underway. Preliminary text-field scan suggested non-identical records at repeated epochs. Running python -m research.duplicates to compare SGP4 motion inputs numerically after decay handling, then repeat affected 30-day SGP4 forecasts with last records instead of first. Preserve original policy and results.
- Duplicate count check caught 891 extra repeats across separate archive files. Revised scan uses one record map across all years and requires reconciliation before releasing its report.
- E09 numerical duplicate audit reconciled 220,460 duplicates. Of those 633 had distinct motion parameters. Only two scored SGP4 30-day cases had origin or target conflicts. Max absolute change 0.857 km. Both extra cohorts complete: 36 Fengyun and 51 Cosmos-1408 three-way pairs. See results/extension/paired-30d.pdf.
- E09 joint event test starts: python -m debris.run --tag pilot --fold both2009 --seed 0 --limit 3 --model density --fast --weather persistence observed. Hold out both 2009 parents together. Before inspecting outcomes, freeze the supplementary evaluation at 32 additional stable hash IDs per parent (64 per event); exclude the six pilot IDs. No early retuning.
- Selection audit and figure saved at results/catalogue-reference/selection.csv and coverage.pdf. At 180 days the scored sample median starting altitude was 788 km versus 531 km for unscored tracks. Paper sections 1Ã¢â‚¬â€œ5 now include numerical evidence and sensitivity checks. 16 tests passed.
- E09 joint 2009 fold seed 0 pilot complete with both modes and paired summaries. Running python -m research.event2009 then python -m research.matched_report. Records and checkpoints in results/extension/both2009/n64.
- E09 joint 2009 extension complete. 49 matched cases of 64. python -m research.verify_stage verified all three folds, 192 additional IDs and 136 matched comparisons. See results/extension/verified.json. Density beat fixed on 107 and SGP4 on 21. No change to the original failed pilot gate.
- E10 in progress. Reconcile manuscript sections 6Ã¢â‚¬â€œ7, review notebook and links against results/extension/*/n64/three-way.csv and rerun tests.
- E10 post hoc diagnostics. Run python -m research.paper_tables after verification to compute paired SGP4 gaps, phase and radius errors from saved CSVs and refresh the draft tables. No training or changes to selection.
- E10 draft results generated from verified comparisons. Median learned minus SGP4 errors were +221.08, +465.80 and +1473.65 km. Post hoc radial and phase diagnostics saved. Checking review notebook and regression suite.
- E10 review notebook executed locally and all 16 tests passed with an offline cache warning. E09 prepare named pending queues only for the two diagnostic parent runs. Recheck matching against every score field.

## Completed checkpoint Ã‚Â· E09 diagnostic parent runs

All 136 three-way rows verified against source scores and target epochs. No training command running. The two named queues are pending, created with --plan-only. E06 still requires independent calibration data with known scale and comparable epochs. Current TLEs cannot resolve that ambiguity. Recheck for new calibration data before resuming the independent predictive experiments.

1. From Z:\Major in PowerShell set $env:PYTHONPATH='.deps'. Keep data/clean inputs and results/pilot in place. Run only the next bounded unit below. Rerun the same command if interrupted. Check results/pilot/queue-density-iridium-s0.json and iridium/seed0/density/complete.json, both weather outputs, training losses and failures before reporting.
   
   python -m research.run_grid --tag pilot --folds iridium --seeds 0 --limit 3 --models density --fast --stage iridium-s0

   python -m debris.report results/pilot/iridium/seed0

   python -m debris.report results/pilot/iridium/seed0 observed

2. Log evidence here. Then run python -m research.run_grid --tag pilot --folds cosmos2251 --seeds 0 --limit 3 --models density --fast --stage cosmos2251-s0 and repeat checks and reports with cosmos2251 in place of iridium. Treat both as within-event diagnostics.
3. Keep E09 open for encoder, joint, seeds 1Ã¢â‚¬â€œ4, aggregated metrics and calibration checks. Make fresh named queues one bounded job at a time. Before scaling, freeze a larger cohort, computational budget, validation design, area assumptions, step and force tests, weather and censoring sensitivities, and simple prefix-fit comparator. Preserve all pilot outputs. E10 still needs full-text prior work review, independent validation, team review and authorized college Planner updates before submission.

Final check of this stage: manuscript regenerated successfully and 16 tests passed with one Astropy cache permission warning. Next pending unit remains Iridium above.
## S01 Ã‚Â· SGP4 enhancement requested
No new physical calibration source in data/raw. Keep E06 open. Resume E09 Iridium using the named queue above while studying SGP4 residual learning. S01 literature and notes, S02 reconstruct exact baseline states, S03 prefix drag and ML ablations, S04 verify and document. Keep old comparisons separate.
- S01 notes reviewed. S02 run python -m research.sgp4_states. Checkpoint results/sgp4-hybrid-v1/states-{h}.csv. Freeze primary at 30 days, secondary 7/90/180. All scored catalogue IDs. Compare raw SGP4, prefix median B* reinitialization, boosted signed in-plane phase on raw with and without drag history, boosted phase on smoothed. Clip learned rotation to Ã‚Â±0.10 rad. Hold out each whole event. No tuning on outcomes. Keep raw failures and fall back to original on smoothed propagation errors.
- S02 30 and 7 days saved. At 90d absolute tolerance failed. Archived original script and manifest. Resume with 1 mm plus 2e-15 relative tolerance logging every larger-than-1-mm discrepancy to results/sgp4-resume.log.
- S02 complete. One 7.63 mm rounding difference on 42.85 billion km outlier 31859. Keep all raw extremes. S03a run python -m research.area_extension on 192 IDs, one checkpoint per ID under results/area-extension, up to 8 prefix arcs with persistence, bounds 0.002 to 0.2, 0.02 fallback on no fit. See results/area-extension.log.
- S03b python -m research.phase_ml. Fixed 80 iterations histogram boosting absolute loss, 7 leaves, minimum 40, rate .05, seed 42. Saved models and scores per horizon/event under results/sgp4-hybrid-v1/phase. Basic includes current B*, full adds history and cadence.
- S03b completed 36 phase models. All 12 event/horizon reports saved. At 30d basic phase helped only Cosmos-1408 by median. Post hoc S03c freeze a second approach for 30 days. Last up to seven retained TLEs propagated independently. Use the median relative phase and a learned interpolation constrained between latest and median, plus a fixed halfway comparator. Phase cap retained. Exclude failed or out-of-domain candidate states and fall back to latest if fewer than three valid candidates. Use event splits, no outcome tuning.
- S03c run python -m research.tle_pool. Outputs in results/sgp4-hybrid-v1/pool30. Boosted median fraction with clipped ratio target, omit near-zero shifts from training only.
- S03c pool30 complete. Learned interpolation tied SGP4 on all Cosmos-1408 cases. S04 audit persisted predictions, RCS classes, A/m boundary rates and branch failures. Zenodo record 19439308 verified via API, checksum manifest in data/raw. Reduced-order assimilated state 4.25 GB, not an independent known A/m anchor. TU Delft public archive timed out.
- E09 Iridium density seed 0 complete. 34 updates, 18 training files, zero failed arcs. Both reports complete. 30d persistence fixed 216.23 km and density 211.32 km, 3 pairs. S04 math and protocol written in SGP4_STUDY.md. A/m first two events 41/42 and 52/54 fitted at bounds.
- E09 next run python -m research.run_grid --tag pilot --folds cosmos2251 --seeds 0 --limit 3 --models density --fast --stage cosmos2251-s0 then both reports. Log results/pilot/cosmos2251-s0.log.
- S05 exploratory after boundary issue. Freeze new estimator on same 192 IDs before running. Use all prefix TLE mean semimajor axes and integrated daily NRLMSIS drag exposure, 32 eccentric anomaly points, 100 m regularization scale per 0.02 mÃ‚Â²/kg deviation, plus diagnostic 30/300 m fits. Persistence per UTC day, prior fallback when unavailable. Score only the 100 m setting. Preserve S03a.
- S05 python -m research.energy_area now running. Per-object files and cumulative scores under results/energy-area. Resume identical command.
- S04 python -m research.audit_hybrid --models-only passed, all 36 phase models and 3 pooling models replayed. S06 exploratory same-event 30-day adaptation, distinct from event transfer. Counts examined for feasibility only. Freeze at breakup UTC day +90 days. Fit only target epochs at least 7 days before cutoff, test only forecast origins on or after cutoff. Compare original SGP4 with median training angle and the same basic/history learners and frozen cross-event predictions. No outcome selection. Re-run at 60 and 120 days for sensitivity and keep all results.
- S03a complete. 155 valid area estimates of 192 selected, 111 boundary hits. S06 python -m research.event_adaptation completed all 9 split scenarios. Day 90 history medians slightly lower in three events but win counts below half on two, and simpler methods outperform on some events. Audit cutoffs and matched IDs before interpretation.
- S06 python -m research.adaptation_audit replayed all local models. Descriptive within-event bootstraps of differences of medians at day 90 all include zero. Run python -m research.hybrid_figure. Compare absolute values and percentages with verification CSV.
- S07 demonstration CLI. Run python -m research.forecast_demo using default ID 51512, then verify the predicted angle at the recorded epoch for one test ID per event. Save demo JSON separately. Comparison graphic plotted and inspected.
- S07 forecast demo complete. At recorded epochs, checks passed for IDs 30940, 34846 and 51512 against saved local history predictions. Default free 30-day result saved in results/sgp4-hybrid-v1/demo/.
- S05 complete and audited, 22 tests passed. Energy estimator 7/162 boundary hits vs 111/155 arc fits. On 49 matched Cosmos-1408 objects median 3485.05 km vs SGP4 5095.58. SGP4 still leads on other events. 
- S08 post hoc follow-up frozen before new energy predictions. Take next 64 Cosmos-1408 IDs in original SHA-256 order after original pilot and extension. Unchanged 100 m regularization, compare all matched 30d persistence predictions to raw SGP4. No additional controls or tuning. Selection is exploratory, SGP4 reference outcomes were previously available. Run python -m research.energy_followup with per-ID checkpoints.
- S04Ã¢â‚¬â€œS07 documentation saved in SGP4_STUDY.md, ARCHITECTURE.md, RESEARCH_PROTOCOL.md and PAPER_DRAFT.md sections 8Ã¢â‚¬â€œ9. Day 90 model verification and tests passed. Follow-up and Cosmos-2251 pending final checks.
- E09 Cosmos-2251 seed 0 density complete. 34 updates, 18 training records, zero failed arcs, both reports saved. Three 30-day persistence pairs, fixed 473.08 km, density 467.39 km. All five fixed and density seed-0 holdouts complete.

## Completed checkpoint Ã‚Â· E09 encoder and joint pilots

S08 complete. The 64 extra IDs were independently checked against ranks 68Ã¢â‚¬â€œ131, source epochs and SGP4 scores. Of 43 matched, decay improved 20. Median errors 3885.57 vs 3985.83 km, median paired change +108.23 km. See SGP4_STUDY.md, PAPER_DRAFT.md and results/energy-followup/complete.json. No process left running. Tests 22 passed with an Astropy cache permissions warning. Keep these results and all earlier manifests.

1. Check E06 for any new independent scale reference. No verified anchor currently available. Do not treat the assimilated density metadata or fitted areas as calibration. Continue independent predictive work.
2. The next E09 queue is prepared only. From Z:\Major use the commands below in order. If interrupted rerun the training line unchanged. Check queue status, complete.json, training failures and both forecast folders under results/pilot/cosmos1408/seed0/encoder before reports. Log results here.
   
   $env:PYTHONPATH='.deps'

   python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 0 --limit 3 --models encoder --fast --stage cosmos1408-s0

   python -m debris.report results/pilot/cosmos1408/seed0

   python -m debris.report results/pilot/cosmos1408/seed0 observed

3. Repeat encoder with stage suffix matching fold on fengyun, both2009, iridium and cosmos2251, then joint on all five. Keep the same settings. Inspect inferred area distributions, collapsed or saturated predictions and failure rates. Do not edit the hashed debris package under existing pilot tags. Preserve the multi-seed grid and E10 requirements above.
4. Before a new large trial lock validation splits and a separate confirmation sample. Test correction abstention, penalty sensitivity on forecasts, and prefix-area versus density-only versus both with equal training budgets. Include constant phase, standard SGP4 and simple smoothing. Keep same-event adaptation distinct from transfer. The project still needs full-paper review, independent physical evidence for any density claim, reproducible environment review and college submission preparation.
- E09 resumed. No new calibration files for E06. Running python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 0 --limit 3 --models encoder --fast --stage cosmos1408-s0. Log results/pilot/encoder-cosmos1408.log.
- E09 Cosmos-1408 encoder reused saved optimizer checkpoint. 18 train files, 34 updates, no failed arcs, both modes reported. Existing joint checkpoint to verify at joint step. Starting python -m research.run_grid --tag pilot --folds fengyun --seeds 0 --limit 3 --models encoder --fast --stage fengyun-s0. Log results/pilot/encoder-fengyun.log.
- E09 runner research/finish_pilots.py will continue after the active Fengyun encoder job. On interruption ensure no live training writer before using $env:PYTHONPATH='.deps' and python -m research.finish_pilots. It verifies checkpoints, area values, status and matching errors and updates this file before advancing. Keep hashed debris sources unchanged.
- V01 independent additional cohort. Freeze before looking at scores. CZ-6A 2022-151 debris, from 2022-11-12 05:29 UTC through 2022-12-31. Never add to existing training folders. Select by SATCAT name and launch, preserve source order for duplicates and require the entire 14d prefix window. Primary 30d Ã‚Â±1d, diagnostic 7d Ã‚Â±12h. Report incomplete-window sensitivity, failures and missingness. Compare SGP4, fixed, encoder, density, joint and energy. Use already frozen Cosmos-1408 holdout weights for all learned modes because that fold is chronological and complete before selecting this event. No fit on CZ-6A, no post-selection of training fold. Evaluate all matched tracks. Keep 192-object follow-up separate.
- V01 running python -m research.cz6a_data. Separate extraction, weather and membership checks under results/cz6a-v1. Preserve elements.csv if interrupted.
- V01 complete. 19,925 distinct states on 477 tracks from 800 catalogue members. Of 346 eligible prefixes, 332 seven-day targets and zero 30-day targets. Keep the null primary coverage. V02 seven-day only unless a 2023 supplement arrives. Requested archive as optional. Never mix time windows in one output.
- V03 freeze NOAA 17 and Yunhai 1-02 before scores. NASA ODQN 25(2) dates March 10 and March 18, 2021. Exclude NOAA 38555 (pre-existing ID) and any pre-event tracks. Keep 426 days from event, all named debris with matching launch and no training overlap. Same six models, settings, complete-prefix requirement and primary 30d / diagnostic 7d as V01. No comparison-based retraining. Run python -m research.transfer_data. If 2023 arrives use --supplement to extend CZ-6A separately.
- V02 running python -m research.transfer_score cz6a-v1 with the pre-existing E08 weights. Per-object checkpoints results/cz6a-v1/frozen. Record each new event in turn.
- V03 prepared both March cohorts. NOAA 17 has 50,184 states, 106 eligible 30d cases and 97 at 7d. Yunhai has 18,272 states, 28 at 30d and 27 at 7d. No training overlap. V04 score noaa17 then yunhai after V02. Never pool across events or horizons.
- V05 2023 archive supplied. Running python -m research.transfer_data --supplement, preserving results/cz6a-v1. Use full 426d observation window, identical membership, models and evaluation rule. Score cz6a after March events. Separate risk diagnostic R01 from trajectory models.

- E09 encoder cosmos1408 verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 2 pairs, median 8448.35 km. Both reports and results\ablation-seed0\encoder-cosmos1408.json saved.

- E09 encoder fengyun verified. 36 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 2 pairs, median 384.11 km. Both reports and results\ablation-seed0\encoder-fengyun.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds both2009 --seeds 0 --limit 3 --models encoder --fast --stage both2009-s0. Check results\pilot\both2009\seed0\encoder and restart via python -m research.finish_pilots after interruption.
- R01 ESA retrospective auxiliary study. Training CSV only. Feasibility count 8,287 events with nonnegative final TCA below 1 day and at least one report at least 2 days prior, 67 final log risks >= -6. Freeze five grouped mission folds, latest log risk ranking, logistic and histogram boosting, average precision primary, F2 and confusion counts diagnostic using nested mission folds for threshold selection. No collision occurrence labels and no operational use.
- R01 python -m research.risk_study complete. Saved 8,287 event rows, 19 missions, five mission-held-out folds in results/esa-risk-v1. Boosting AP .2367 vs latest .1834 but F2 .3714 vs .4167, 26 vs 19 misses. Outcome is final risk estimate only.
- R01 methods, findings and limitations in RISK_STUDY.md. Next independent analysis after each event fold passes E09 verification uses research.encoder_analysis on its untouched-by-training prefix features and the previously examined 64-object follow-up, persistence 30d. Assess saturation |log offset| >= 2.95, spread, failures and paired errors. Keep the original cohorts unchanged.
- E09A running python -m research.encoder_analysis encoder cosmos1408. Resume using research/encoder_queue.ps1.
- V05 extended CZ-6A verified. 345,999 retained states on 793 tracks. 672 eligible 30d and 656 7d. The 2022-only results overlap with this cohort and must stay separate. No new training. E09A queue active, starts only after the corresponding E09 verification receipt exists.
- Transfer cz6a-v1 saved all score files and summary. {"objects": 332, "rows": 332, "counts": {"7": 332}}
- Transfer run python -m research.transfer_score noaa17. Per-ID outputs results/noaa17-426d/frozen. Resume identically if interrupted.
- Optional CPU helper for the current noaa17 evaluation running python -m research.transfer_shard noaa17 1 2. Same frozen inference and per-ID files. Only the main transfer_score command is needed to resume.
- E09A encoder cosmos1408 completed. 1658 prefixes, 0 saturated, 50 of 64 supplementary forecasts scored. See results/ablation-seed0/encoder/cosmos1408/complete.json
- E09A running python -m research.encoder_analysis encoder fengyun. Resume using research/encoder_queue.ps1.
- E09B exploratory control motivated by the 1.43% coefficient of variation on the Cosmos-1408 encoder prefixes. For each model and event compute the median implied area of its original eligible training IDs only. Substitute that scalar into the identical learned force model, keeping joint density weights. Compare 30d persistence errors on all matched 64-object supplementary cases. Report failures. No refitting or test-cohort centering. Run python -m research.area_control once per verified model and event.

- E09B running encoder cosmos1408. Resume via python -m research.area_control.
- E09A encoder fengyun completed. 1866 prefixes, 0 saturated, 36 of 64 supplementary forecasts scored. See results/ablation-seed0/encoder/fengyun/complete.json

- E09 encoder both2009 verified. 22 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 6 pairs, median 380.69 km. Both reports and results\ablation-seed0\encoder-both2009.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds iridium --seeds 0 --limit 3 --models encoder --fast --stage iridium-s0. Check results\pilot\iridium\seed0\encoder and restart via python -m research.finish_pilots after interruption.
- E09A running python -m research.encoder_analysis encoder both2009. Resume using research/encoder_queue.ps1.

- E09B encoder cosmos1408 completed. 14 wins / 50 pairs against training-median control.

- E09B running encoder fengyun. Resume via python -m research.area_control.
- QA 26 tests passed, one Astropy offline cache permission warning. New tests cover eligibility tie rules, time leakage, F2 training thresholds and common-case summaries. TRANSFER_PROTOCOL.md records the 806 eligible primary labels. V06 next audit counts, label epochs, stored area inference and raw SGP4 scores before writing the results.

- E09B encoder fengyun completed. 22 wins / 36 pairs against training-median control.
- E09A encoder both2009 completed. 1619 prefixes, 0 saturated, 49 of 64 supplementary forecasts scored. See results/ablation-seed0/encoder/both2009/complete.json
- Transfer noaa17 saved all score files and summary. {"objects": 113, "rows": 203, "counts": {"7": 97, "30": 106}}
- Transfer run python -m research.transfer_score yunhai. Per-ID outputs results/yunhai-426d/frozen. Resume identically if interrupted.

- E09B running encoder both2009. Resume via python -m research.area_control.
- Transfer yunhai saved all score files and summary. {"objects": 32, "rows": 55, "counts": {"7": 27, "30": 28}}
- Transfer run python -m research.transfer_score cz6a. Per-ID outputs results/cz6a-426d/frozen. Resume identically if interrupted.

- E09B encoder both2009 completed. 8 wins / 49 pairs against training-median control.
- V06 NOAA 17 score and epoch audit passed. Before closing V06 run python -m research.verify_transfer after CZ-6A full scoring. E09B training-median control won over individual encoder in most pairs, individual wins 44/135 across events. Total endpoint failures must come from scores and not just conditional failure fields.
- Optional CPU helper for the current cz6a evaluation running python -m research.transfer_shard cz6a 2 3. Same frozen inference and per-ID files. Only the main transfer_score command is needed to resume.
- E10 paper sections 10 and 11 begun. Results markers to refresh once E09A/B and V06 are complete. Coverage 944 tracks and 414455 additional states. Risk kept as a separate report.

- E09 encoder iridium verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 3 pairs, median 214.40 km. Both reports and results\ablation-seed0\encoder-iridium.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds cosmos2251 --seeds 0 --limit 3 --models encoder --fast --stage cosmos2251-s0. Check results\pilot\cosmos2251\seed0\encoder and restart via python -m research.finish_pilots after interruption.

- E09 encoder cosmos2251 verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 3 pairs, median 450.68 km. Both reports and results\ablation-seed0\encoder-cosmos2251.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 0 --limit 3 --models joint --fast --stage cosmos1408-s0. Check results\pilot\cosmos1408\seed0\joint and restart via python -m research.finish_pilots after interruption.

- E09 joint cosmos1408 verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 2 pairs, median 8941.91 km. Both reports and results\ablation-seed0\joint-cosmos1408.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds fengyun --seeds 0 --limit 3 --models joint --fast --stage fengyun-s0. Check results\pilot\fengyun\seed0\joint and restart via python -m research.finish_pilots after interruption.
- E09A running python -m research.encoder_analysis joint cosmos1408. Resume using research/encoder_queue.ps1.
- E09A joint cosmos1408 completed. 1658 prefixes, 0 saturated, 50 of 64 supplementary forecasts scored. See results/ablation-seed0/joint/cosmos1408/complete.json

- E09B running joint cosmos1408. Resume via python -m research.area_control.

- E09B joint cosmos1408 completed. 18 wins / 50 pairs against training-median control.

- E09 joint fengyun verified. 36 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 2 pairs, median 382.64 km. Both reports and results\ablation-seed0\joint-fengyun.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds both2009 --seeds 0 --limit 3 --models joint --fast --stage both2009-s0. Check results\pilot\both2009\seed0\joint and restart via python -m research.finish_pilots after interruption.
- E09A running python -m research.encoder_analysis joint fengyun. Resume using research/encoder_queue.ps1.
- Transfer cz6a saved all score files and summary. {"objects": 737, "rows": 1328, "counts": {"7": 656, "30": 672}}
- E09A joint fengyun completed. 1866 prefixes, 0 saturated, 36 of 64 supplementary forecasts scored. See results/ablation-seed0/joint/fengyun/complete.json
- V06 verified. python -m research.verify_transfer and python -m research.ablation_paper external completed. 806 of 806 successful six-way comparisons at 30 days. Joint wins 702 vs fixed, 45 vs SGP4. All 780 supplementary 7d comparisons successful.
- V07 exploratory after V06. Extend the same Cosmos-1408 training-median controls from E09B to all 806 external 30d cases to isolate fragment variation. Same fitted densities and integrations. Also replay already fitted basic and history SGP4 phase regressors trained only on the 2007/2009 data. No parameter changes. Use separate checksummed outputs under results/external-controls.

- E09B running joint fengyun. Resume via python -m research.area_control.
- V07 running python -m research.external_controls --workers 3. Per-case checkpoints and per-event summaries. Use same command to resume.

- E09B joint fengyun completed. 22 wins / 36 pairs against training-median control.
- E10 external results inserted from verified data. python -m research.transfer_figure created results/transfer-audit/comparison.pdf and PNG. Figure inspected. E09A and V07 in progress.

- V07 noaa17 controls complete. 106 cases. See results/external-controls/summary.csv.

- V07 yunhai controls complete. 28 cases. See results/external-controls/summary.csv.

- E09 joint both2009 verified. 22 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 6 pairs, median 374.47 km. Both reports and results\ablation-seed0\joint-both2009.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds iridium --seeds 0 --limit 3 --models joint --fast --stage iridium-s0. Check results\pilot\iridium\seed0\joint and restart via python -m research.finish_pilots after interruption.
- E09A running python -m research.encoder_analysis joint both2009. Resume using research/encoder_queue.ps1.
- E09A joint both2009 completed. 1619 prefixes, 0 saturated, 49 of 64 supplementary forecasts scored. See results/ablation-seed0/joint/both2009/complete.json
- E09A comparisons complete. Audit results/ablation-seed0/summary.csv against saved scores before writing the manuscript.

- E09B running joint both2009. Resume via python -m research.area_control.

- E09B joint both2009 completed. 8 wins / 49 pairs against training-median control.
- E09B complete. Joint individual wins 48/135, encoder 44/135. Read per-model failures from each scores.csv or coverage.csv. The original area-control.csv individual_failures column counts only failures when the control succeeded. Use coverage.csv for unconditional failures. Generate with python -m research.ablation_paper internal after all pilot receipts exist.

- V07 cz6a controls complete. 672 cases. See results/external-controls/summary.csv.

- E09 joint iridium verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 3 pairs, median 208.67 km. Both reports and results\ablation-seed0\joint-iridium.json saved.

- E09 Running python -m research.run_grid --tag pilot --folds cosmos2251 --seeds 0 --limit 3 --models joint --fast --stage cosmos2251-s0. Check results\pilot\cosmos2251\seed0\joint and restart via python -m research.finish_pilots after interruption.
- V07 and R01 audit passed via python -m research.verify_controls. Frozen joint individual wins vs constant 261/806. Encoder 240/806. History phase vs SGP4 316/806. Paper abstract, methods and conclusions revised. E09A internal tables await final seed-0 receipt.
- E10 review notebook extended with chronological evaluation, individual area control and separate ESA exercise. Validated with nbformat and ran all code cells successfully under MPLBACKEND=Agg. E09 last combined-model pilot Cosmos-2251 running.

- E09 joint cosmos2251 verified. 34 updates, 0 failed arcs, 0 failed endpoints across weather modes. 30d persistence 3 pairs, median 440.94 km. Both reports and results\ablation-seed0\joint-cosmos2251.json saved.

## Historical resume point Ã‚Â· E09 seed 1 (completed below)

- [x] Seed 0 encoder before joint across five folds. All ten receipts, both weather modes, 320 total updates including two resumed Cosmos-1408 checkpoints. No failed pilot training arcs or pilot prediction integrations. E09A/B supplementary results verified separately, 135 common labels with two integrations failing per learned-area method. Paper sections 10Ã¢â‚¬â€œ12 regenerated and reviewed.
- [x] V01Ã¢â‚¬â€œV07 completed including the added 2023 archive, three later events, 806 30-day cases, 780 seven-day cases, verification and controls. R01 completed independently on ESA data. All 26 tests passed, one nonfatal Astropy cache warning. Notebook validated and executed, local links checked. No running commands.
- [x] First recheck E06 for newly supplied calibration data. A real density/area scale reference remains unresolved. Current estimates describe effective drag. Keep E09 predictive comparisons independent.
- [x] Initial seed 1 reference command, completed below. In Z:\Major PowerShell set $env:PYTHONPATH='.deps' and run the command below. Its pending queue is results/pilot/queue-fixed-cosmos1408-s1.json. If interrupted rerun identically and inspect the per-object progress, complete.json and both mode folders under results/pilot/cosmos1408/seed1/fixed.

  python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 1 --limit 3 --models fixed --fast --stage cosmos1408-s1

  python -m debris.report results/pilot/cosmos1408/seed1

  python -m debris.report results/pilot/cosmos1408/seed1 observed

- [x] Log evidence here after each unit. For seed 1 repeat with density, encoder and joint individually, using the same suffix for that fold and seed. Verify both reports before moving to fengyun, both2009, iridium, cosmos2251 in order. Repeat seeds 2Ã¢â‚¬â€œ4. Do not run aggregate until each fold has every model on all five seeds. The seed-0 verification runners are specific to seed 0. Maintain original code hashes or use a fresh experiment tag. Neither test data nor the extra cohorts should be used to tune the original runs.
- [ ] E10 targeted source checks and second install completed in E10_REVIEW.md. Independent tracking validation, author review and authorized college Planner updates remain open. Before scaling training, freeze a larger training/validation protocol and reserve fresh data for confirmation. Consider a scalar drag calibration as a baseline, given the weak individual-area results. No external submission performed.
- E09 resumed. E06 no new known calibration records in data/raw. Running python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 1 --limit 3 --models fixed --fast --stage cosmos1408-s1. Verify both reports before learned runs.
- Seed 1 Cosmos-1408 fixed complete, both reports match seed 0. Running reference python -m research.run_grid --tag pilot --folds cosmos1408 --seeds 1 --limit 3 --models density --fast --stage cosmos1408-s1. Log results/pilot/density-cosmos1408-s1.log. Investigate optional acceleration on separate tag with numerical parity checks.
- ACC01 timing and parity protocol before batch. Implement separate compiled full-force RK4 trajectory and local complex-step Jacobian adjoint. Require relative gradient norm error <1e-5 on density, encoder and joint test arcs and compare full seed-0 Cosmos-1408 trajectories and learned weights against stored PyTorch pilots. Maximum position discrepancy 100 m at any scored label and max weight difference 1e-5 before release. Recheck against the fresh seed-1 reference. Never mix incompatible code under pilot.
- ACC01 all six gradient comparisons passed (max relative error 1.07e-13, results/adjoint-validation.json). Beginning seed-0 Cosmos-1408 replay under results/pilot-compiled-v1 with separate engine hash. Keep reference density seed 1 running.

- ACC01 Cosmos-1408 seed 0 fixed verified {'weight': 0.0, 'position_m': 0.03951469397627617, 'loss': 0.0}.

- ACC01 Cosmos-1408 seed 0 density verified {'weight': 4.831857136622375e-12, 'position_m': 0.04199414778966793, 'loss': 1.2427479045840073e-09}.

- ACC01 Cosmos-1408 seed 0 encoder verified {'weight': 1.28758947948171e-11, 'position_m': 0.0377099501944338, 'loss': 9.362539632462585e-10}.

- ACC01 Cosmos-1408 seed 0 joint verified {'weight': 7.282452418877483e-12, 'position_m': 0.0783323139593261, 'loss': 2.256325792870939e-09}.
- E09 start python -m research.seed_sweep. Serial 100 jobs (20 seed-0 parity replays and 80 new jobs). Separate results/pilot-compiled-v1/progress.json. Check fresh seed 1 density parity before encoder. Both weather reports before each next job and no aggregate before complete grid.

- E09 Starting cosmos1408/seed0/fixed. Outputs results\pilot-compiled-v1\cosmos1408\seed0\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed0/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 7810.99 km, 2 paired.

- E09 Starting cosmos1408/seed0/density. Outputs results\pilot-compiled-v1\cosmos1408\seed0\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed0/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8220.29 km, 2 paired.

- E09 Starting cosmos1408/seed0/encoder. Outputs results\pilot-compiled-v1\cosmos1408\seed0\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed0/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8448.35 km, 2 paired.

- E09 Starting cosmos1408/seed0/joint. Outputs results\pilot-compiled-v1\cosmos1408\seed0\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed0/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8941.91 km, 2 paired.

- E09 Starting fengyun/seed0/fixed. Outputs results\pilot-compiled-v1\fengyun\seed0\fixed. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed0/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 386.14 km, 2 paired.

- E09 Starting fengyun/seed0/density. Outputs results\pilot-compiled-v1\fengyun\seed0\density. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed0/density. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 385.38 km, 2 paired.

- E09 Starting fengyun/seed0/encoder. Outputs results\pilot-compiled-v1\fengyun\seed0\encoder. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed0/encoder. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 384.11 km, 2 paired.

- E09 Starting fengyun/seed0/joint. Outputs results\pilot-compiled-v1\fengyun\seed0\joint. Resume via python -m research.seed_sweep.
- F01 exploratory area encoder v2. Freeze before candidate scoring. Training pool first 96 SHA-256-ranked 30d labelled prefixes per original 2007 and two 2009 clouds. First 80 fit, last 16 validation in each. Later 806 NOAA 17, Yunhai and CZ-6A labels evaluation only. Previously examined events, no independent confirmation claim. Target persistence 30d. Use prefix mean-element history and energy prior, bounded correction grid factors 1/4, 1/2, 1, 2, 4 clipped at area limits. Optimize expected log1p(km) + 0.05 log-factor squared via softmax over candidate costs, penalize propagation failures. Compare training-only common factor with identical objective, raw energy, original encoder, fixed and SGP4. 5 seeds, 120 epochs, no selection on later events. Final forecast uses geometric mean of five area estimates, scored by actual integration. Capture failures separately. No physical scale claim.

- E09 Verified fengyun/seed0/joint. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 382.64 km, 2 paired.

- E09 Starting both2009/seed0/fixed. Outputs results\pilot-compiled-v1\both2009\seed0\fixed. Resume via python -m research.seed_sweep.
- F01 running python -m research.area2_data. Per-ID prefix inputs under results/area-v2/features. Check 806 energy priors against previous outputs.

- E09 Verified both2009/seed0/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 393.02 km, 6 paired.

- E09 Starting both2009/seed0/density. Outputs results\pilot-compiled-v1\both2009\seed0\density. Resume via python -m research.seed_sweep.
- E09 seed 1 reference Cosmos-1408 density finished, 30d persistence median 8111.47 km on two pairs, observed 9438.52 km. Original files preserved. Compiled sweep replay continues.

- E09 Verified both2009/seed0/density. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 388.65 km, 6 paired.

- E09 Starting both2009/seed0/encoder. Outputs results\pilot-compiled-v1\both2009\seed0\encoder. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed0/encoder. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 380.69 km, 6 paired.

- E09 Starting both2009/seed0/joint. Outputs results\pilot-compiled-v1\both2009\seed0\joint. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed0/joint. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 374.47 km, 6 paired.

- E09 Starting iridium/seed0/fixed. Outputs results\pilot-compiled-v1\iridium\seed0\fixed. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed0/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.23 km, 3 paired.

- E09 Starting iridium/seed0/density. Outputs results\pilot-compiled-v1\iridium\seed0\density. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed0/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 211.32 km, 3 paired.

- E09 Starting iridium/seed0/encoder. Outputs results\pilot-compiled-v1\iridium\seed0\encoder. Resume via python -m research.seed_sweep.
- F01 features verified, 240 fit / 48 validation / 806 evaluation, all 806 energy priors reproduced within 1e-12. F02 python -m research.area2_rollout grid 3. Per-object checkpoints under results/area-v2/grid. Use the identical command if interrupted.

- E09 Verified iridium/seed0/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 214.40 km, 3 paired.

- E09 Starting iridium/seed0/joint. Outputs results\pilot-compiled-v1\iridium\seed0\joint. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed0/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 208.67 km, 3 paired.

- E09 Starting cosmos2251/seed0/fixed. Outputs results\pilot-compiled-v1\cosmos2251\seed0\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed0/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 473.08 km, 3 paired.

- E09 Starting cosmos2251/seed0/density. Outputs results\pilot-compiled-v1\cosmos2251\seed0\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed0/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 467.39 km, 3 paired.

- E09 Starting cosmos2251/seed0/encoder. Outputs results\pilot-compiled-v1\cosmos2251\seed0\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed0/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 450.68 km, 3 paired.

- E09 Starting cosmos2251/seed0/joint. Outputs results\pilot-compiled-v1\cosmos2251\seed0\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed0/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 440.94 km, 3 paired.

- E09 Starting cosmos1408/seed1/fixed. Outputs results\pilot-compiled-v1\cosmos1408\seed1\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed1/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 7810.99 km, 2 paired.

- E09 Starting cosmos1408/seed1/density. Outputs results\pilot-compiled-v1\cosmos1408\seed1\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed1/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8111.47 km, 2 paired.

- E09 Starting cosmos1408/seed1/encoder. Outputs results\pilot-compiled-v1\cosmos1408\seed1\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed1/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8449.19 km, 2 paired.

- E09 Starting cosmos1408/seed1/joint. Outputs results\pilot-compiled-v1\cosmos1408\seed1\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed1/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8820.21 km, 2 paired.

- E09 Starting fengyun/seed1/fixed. Outputs results\pilot-compiled-v1\fengyun\seed1\fixed. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed1/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 386.14 km, 2 paired.

- E09 Starting fengyun/seed1/density. Outputs results\pilot-compiled-v1\fengyun\seed1\density. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed1/density. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 385.73 km, 2 paired.

- E09 Starting fengyun/seed1/encoder. Outputs results\pilot-compiled-v1\fengyun\seed1\encoder. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed1/encoder. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 381.80 km, 2 paired.

- E09 Starting fengyun/seed1/joint. Outputs results\pilot-compiled-v1\fengyun\seed1\joint. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed1/joint. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 380.58 km, 2 paired.

- E09 Starting both2009/seed1/fixed. Outputs results\pilot-compiled-v1\both2009\seed1\fixed. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed1/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 393.02 km, 6 paired.

- E09 Starting both2009/seed1/density. Outputs results\pilot-compiled-v1\both2009\seed1\density. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed1/density. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 390.86 km, 6 paired.

- E09 Starting both2009/seed1/encoder. Outputs results\pilot-compiled-v1\both2009\seed1\encoder. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed1/encoder. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 376.32 km, 6 paired.

- E09 Starting both2009/seed1/joint. Outputs results\pilot-compiled-v1\both2009\seed1\joint. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed1/joint. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 372.81 km, 6 paired.

- E09 Starting iridium/seed1/fixed. Outputs results\pilot-compiled-v1\iridium\seed1\fixed. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed1/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.23 km, 3 paired.

- E09 Starting iridium/seed1/density. Outputs results\pilot-compiled-v1\iridium\seed1\density. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed1/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 213.90 km, 3 paired.

- E09 Starting iridium/seed1/encoder. Outputs results\pilot-compiled-v1\iridium\seed1\encoder. Resume via python -m research.seed_sweep.
- F05 holdout plan fixed before outcomes. NASA TP-20220019160 Table 2.2 identifies Resurs O1 1994-074A breakup on 2020-08-27. Chosen by local membership coverage. No 2020 archive here. Separate late-tracking stress test anchored at 2021-01-01 UTC, first 14 available days per object within 426-day snapshot. Exclude missing history and apply same prefix and 30d eligibility rules. Do not conflate with first observations after breakup. Freeze five-seed v2 and scalar before scoring. Primary paired median difference vs unmodified decay, compare training scalar, original encoder, fixed and SGP4 as diagnostics. Do not retrain after inspection. Extract under a new folder.

- E09 Verified iridium/seed1/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 218.28 km, 3 paired.

- E09 Starting iridium/seed1/joint. Outputs results\pilot-compiled-v1\iridium\seed1\joint. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed1/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 215.74 km, 3 paired.

- E09 Starting cosmos2251/seed1/fixed. Outputs results\pilot-compiled-v1\cosmos2251\seed1\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed1/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 473.08 km, 3 paired.

- E09 Starting cosmos2251/seed1/density. Outputs results\pilot-compiled-v1\cosmos2251\seed1\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed1/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 469.67 km, 3 paired.

- E09 Starting cosmos2251/seed1/encoder. Outputs results\pilot-compiled-v1\cosmos2251\seed1\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed1/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 439.03 km, 3 paired.

- E09 Starting cosmos2251/seed1/joint. Outputs results\pilot-compiled-v1\cosmos2251\seed1\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed1/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 431.65 km, 3 paired.

- E09 Starting cosmos1408/seed2/fixed. Outputs results\pilot-compiled-v1\cosmos1408\seed2\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed2/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 7810.99 km, 2 paired.

- E09 Starting cosmos1408/seed2/density. Outputs results\pilot-compiled-v1\cosmos1408\seed2\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed2/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8251.25 km, 2 paired.

- E09 Starting cosmos1408/seed2/encoder. Outputs results\pilot-compiled-v1\cosmos1408\seed2\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed2/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8288.69 km, 2 paired.

- E09 Starting cosmos1408/seed2/joint. Outputs results\pilot-compiled-v1\cosmos1408\seed2\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed2/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8793.81 km, 2 paired.

- E09 Starting fengyun/seed2/fixed. Outputs results\pilot-compiled-v1\fengyun\seed2\fixed. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed2/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 386.14 km, 2 paired.

- E09 Starting fengyun/seed2/density. Outputs results\pilot-compiled-v1\fengyun\seed2\density. Resume via python -m research.seed_sweep.
- F05 input extraction python -m research.area2_holdout prepare. Do not score until fit and primary evaluation are frozen.

- E09 Verified fengyun/seed2/density. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 385.36 km, 2 paired.

- E09 Starting fengyun/seed2/encoder. Outputs results\pilot-compiled-v1\fengyun\seed2\encoder. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed2/encoder. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 382.14 km, 2 paired.

- E09 Starting fengyun/seed2/joint. Outputs results\pilot-compiled-v1\fengyun\seed2\joint. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed2/joint. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 380.16 km, 2 paired.

- E09 Starting both2009/seed2/fixed. Outputs results\pilot-compiled-v1\both2009\seed2\fixed. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed2/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 393.02 km, 6 paired.

- E09 Starting both2009/seed2/density. Outputs results\pilot-compiled-v1\both2009\seed2\density. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed2/density. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 387.61 km, 6 paired.

- E09 Starting both2009/seed2/encoder. Outputs results\pilot-compiled-v1\both2009\seed2\encoder. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed2/encoder. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 377.46 km, 6 paired.

- E09 Starting both2009/seed2/joint. Outputs results\pilot-compiled-v1\both2009\seed2\joint. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed2/joint. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 369.41 km, 6 paired.

- E09 Starting iridium/seed2/fixed. Outputs results\pilot-compiled-v1\iridium\seed2\fixed. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed2/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.23 km, 3 paired.

- E09 Starting iridium/seed2/density. Outputs results\pilot-compiled-v1\iridium\seed2\density. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed2/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 211.12 km, 3 paired.

- E09 Starting iridium/seed2/encoder. Outputs results\pilot-compiled-v1\iridium\seed2\encoder. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed2/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 218.87 km, 3 paired.

- E09 Starting iridium/seed2/joint. Outputs results\pilot-compiled-v1\iridium\seed2\joint. Resume via python -m research.seed_sweep.
- F02 complete, 288 training/validation response curves. F03 python -m research.area2_fit. AdamW (.01), 120 epochs, full-batch, seed 0Ã¢â‚¬â€œ4. Cost assigns 20000 km to failed candidates. Predictions geometric means over area choices and seeds. Compare the global training-minimum grid factor, original energy and common training-median predicted area.

- E09 Verified iridium/seed2/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 214.09 km, 3 paired.

- E09 Starting cosmos2251/seed2/fixed. Outputs results\pilot-compiled-v1\cosmos2251\seed2\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed2/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 473.08 km, 3 paired.

- E09 Starting cosmos2251/seed2/density. Outputs results\pilot-compiled-v1\cosmos2251\seed2\density. Resume via python -m research.seed_sweep.

- F03 seed 0 complete, 120 epochs. Grid validation cost 5.82855. results\area-v2\fit\seed0.pt

- F03 seed 1 complete, 120 epochs. Grid validation cost 5.81598. results\area-v2\fit\seed1.pt

- F03 seed 2 complete, 120 epochs. Grid validation cost 5.81672. results\area-v2\fit\seed2.pt

- E09 Verified cosmos2251/seed2/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 465.65 km, 3 paired.

- E09 Starting cosmos2251/seed2/encoder. Outputs results\pilot-compiled-v1\cosmos2251\seed2\encoder. Resume via python -m research.seed_sweep.

- F03 seed 3 complete, 120 epochs. Grid validation cost 5.81633. results\area-v2\fit\seed3.pt

- F03 seed 4 complete, 120 epochs. Grid validation cost 5.81606. results\area-v2\fit\seed4.pt
- F03 frozen five models, F04 running python -m research.area2_rollout evaluation 3, new 30-day trajectories on 806 cases. Per-ID results under results/area-v2/evaluation. Re-run identical command after interruption.

- E09 Verified cosmos2251/seed2/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 445.38 km, 3 paired.

- E09 Starting cosmos2251/seed2/joint. Outputs results\pilot-compiled-v1\cosmos2251\seed2\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed2/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 432.59 km, 3 paired.

- E09 Starting cosmos1408/seed3/fixed. Outputs results\pilot-compiled-v1\cosmos1408\seed3\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed3/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 7810.99 km, 2 paired.

- E09 Starting cosmos1408/seed3/density. Outputs results\pilot-compiled-v1\cosmos1408\seed3\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed3/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8123.53 km, 2 paired.

- E09 Starting cosmos1408/seed3/encoder. Outputs results\pilot-compiled-v1\cosmos1408\seed3\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed3/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8518.94 km, 2 paired.

- E09 Starting cosmos1408/seed3/joint. Outputs results\pilot-compiled-v1\cosmos1408\seed3\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed3/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8909.20 km, 2 paired.

- E09 Starting fengyun/seed3/fixed. Outputs results\pilot-compiled-v1\fengyun\seed3\fixed. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed3/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 386.14 km, 2 paired.

- E09 Starting fengyun/seed3/density. Outputs results\pilot-compiled-v1\fengyun\seed3\density. Resume via python -m research.seed_sweep.
- F06 robustness check specified after validation selected maximum 4x scalar and before looking at F04 evaluation errors. Retain F04 as primary. For the same 806 cases and later Resurs stress test compute area = prior * exp(w log(proposed/prior)), w = 1 / (1 + (prior_loss_m / 100)^2). Use the existing ridge scale, without choosing a threshold on later outcomes. Apply to both ensemble and scalar. This is a heuristic for drag exposure, not calibrated uncertainty. Report all variants. Do not alter fitted weights.

- E09 Verified fengyun/seed3/density. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 385.57 km, 2 paired.

- E09 Starting fengyun/seed3/encoder. Outputs results\pilot-compiled-v1\fengyun\seed3\encoder. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed3/encoder. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 382.69 km, 2 paired.

- E09 Starting fengyun/seed3/joint. Outputs results\pilot-compiled-v1\fengyun\seed3\joint. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed3/joint. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 381.22 km, 2 paired.

- E09 Starting both2009/seed3/fixed. Outputs results\pilot-compiled-v1\both2009\seed3\fixed. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed3/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 393.02 km, 6 paired.

- E09 Starting both2009/seed3/density. Outputs results\pilot-compiled-v1\both2009\seed3\density. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed3/density. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 389.15 km, 6 paired.

- E09 Starting both2009/seed3/encoder. Outputs results\pilot-compiled-v1\both2009\seed3\encoder. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed3/encoder. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 379.59 km, 6 paired.

- E09 Starting both2009/seed3/joint. Outputs results\pilot-compiled-v1\both2009\seed3\joint. Resume via python -m research.seed_sweep.
- F05 input coverage 95 30d labels. 52 IDs with records before January 2021 excluded by the extraction rule. Running F06 python -m research.area2_guard 2. Then F05 python -m research.area2_holdout score, retaining all forecasts. Inputs and fitted weights frozen.

- E09 Verified both2009/seed3/joint. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 374.18 km, 6 paired.

- E09 Starting iridium/seed3/fixed. Outputs results\pilot-compiled-v1\iridium\seed3\fixed. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed3/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.23 km, 3 paired.

- E09 Starting iridium/seed3/density. Outputs results\pilot-compiled-v1\iridium\seed3\density. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed3/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 212.19 km, 3 paired.

- E09 Starting iridium/seed3/encoder. Outputs results\pilot-compiled-v1\iridium\seed3\encoder. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed3/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 215.78 km, 3 paired.

- E09 Starting iridium/seed3/joint. Outputs results\pilot-compiled-v1\iridium\seed3\joint. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed3/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 211.17 km, 3 paired.

- E09 Starting cosmos2251/seed3/fixed. Outputs results\pilot-compiled-v1\cosmos2251\seed3\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed3/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 473.08 km, 3 paired.

- E09 Starting cosmos2251/seed3/density. Outputs results\pilot-compiled-v1\cosmos2251\seed3\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed3/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 467.01 km, 3 paired.

- E09 Starting cosmos2251/seed3/encoder. Outputs results\pilot-compiled-v1\cosmos2251\seed3\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed3/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 442.96 km, 3 paired.

- E09 Starting cosmos2251/seed3/joint. Outputs results\pilot-compiled-v1\cosmos2251\seed3\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed3/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 431.08 km, 3 paired.

- E09 Starting cosmos1408/seed4/fixed. Outputs results\pilot-compiled-v1\cosmos1408\seed4\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed4/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 7810.99 km, 2 paired.

- E09 Starting cosmos1408/seed4/density. Outputs results\pilot-compiled-v1\cosmos1408\seed4\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed4/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8048.19 km, 2 paired.

- E09 Starting cosmos1408/seed4/encoder. Outputs results\pilot-compiled-v1\cosmos1408\seed4\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed4/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8565.39 km, 2 paired.

- E09 Starting cosmos1408/seed4/joint. Outputs results\pilot-compiled-v1\cosmos1408\seed4\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos1408/seed4/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 8863.57 km, 2 paired.

- E09 Starting fengyun/seed4/fixed. Outputs results\pilot-compiled-v1\fengyun\seed4\fixed. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed4/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 386.14 km, 2 paired.

- E09 Starting fengyun/seed4/density. Outputs results\pilot-compiled-v1\fengyun\seed4\density. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed4/density. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 385.51 km, 2 paired.

- E09 Starting fengyun/seed4/encoder. Outputs results\pilot-compiled-v1\fengyun\seed4\encoder. Resume via python -m research.seed_sweep.
- E09C extend frozen 5-seed models to the original supplementary cohort only after 100 verification receipts. No tuning. Persistence 30d, all 192 IDs in original folds. Matched intersection across all 15 learned predictions, fixed and reference. Record differences per seed, update counts and dispersion without implying calibrated uncertainty. Require seed-0 parity on common successful cases (100 m limit). F04 and F06 still running separately.

- E09 Verified fengyun/seed4/encoder. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 382.47 km, 2 paired.

- E09 Starting fengyun/seed4/joint. Outputs results\pilot-compiled-v1\fengyun\seed4\joint. Resume via python -m research.seed_sweep.

- E09 Verified fengyun/seed4/joint. 36 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 380.92 km, 2 paired.

- E09 Starting both2009/seed4/fixed. Outputs results\pilot-compiled-v1\both2009\seed4\fixed. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed4/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 393.02 km, 6 paired.

- E09 Starting both2009/seed4/density. Outputs results\pilot-compiled-v1\both2009\seed4\density. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed4/density. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 391.26 km, 6 paired.

- E09 Starting both2009/seed4/encoder. Outputs results\pilot-compiled-v1\both2009\seed4\encoder. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed4/encoder. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 374.51 km, 6 paired.

- E09 Starting both2009/seed4/joint. Outputs results\pilot-compiled-v1\both2009\seed4\joint. Resume via python -m research.seed_sweep.

- E09 Verified both2009/seed4/joint. 22 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 371.66 km, 6 paired.

- E09 Starting iridium/seed4/fixed. Outputs results\pilot-compiled-v1\iridium\seed4\fixed. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed4/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.23 km, 3 paired.

- E09 Starting iridium/seed4/density. Outputs results\pilot-compiled-v1\iridium\seed4\density. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed4/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 214.56 km, 3 paired.

- E09 Starting iridium/seed4/encoder. Outputs results\pilot-compiled-v1\iridium\seed4\encoder. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed4/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 216.28 km, 3 paired.

- E09 Starting iridium/seed4/joint. Outputs results\pilot-compiled-v1\iridium\seed4\joint. Resume via python -m research.seed_sweep.

- E09 Verified iridium/seed4/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 214.13 km, 3 paired.

- E09 Starting cosmos2251/seed4/fixed. Outputs results\pilot-compiled-v1\cosmos2251\seed4\fixed. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed4/fixed. 0 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 473.08 km, 3 paired.

- E09 Starting cosmos2251/seed4/density. Outputs results\pilot-compiled-v1\cosmos2251\seed4\density. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed4/density. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 470.71 km, 3 paired.

- E09 Starting cosmos2251/seed4/encoder. Outputs results\pilot-compiled-v1\cosmos2251\seed4\encoder. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed4/encoder. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 444.19 km, 3 paired.

- E09 Starting cosmos2251/seed4/joint. Outputs results\pilot-compiled-v1\cosmos2251\seed4\joint. Resume via python -m research.seed_sweep.

- E09 Verified cosmos2251/seed4/joint. 34 updates, 0 arc failures, 0 failed endpoints. Both reports saved. Persistence 30d median 439.69 km, 3 paired.

- E09 Aggregated cosmos1408 across all five seeds for persistence and observed weather.

- E09 Aggregated fengyun across all five seeds for persistence and observed weather.

- E09 Aggregated both2009 across all five seeds for persistence and observed weather.

- E09 Aggregated iridium across all five seeds for persistence and observed weather.

- E09 Aggregated cosmos2251 across all five seeds for persistence and observed weather.
- E09 complete all 100 jobs and 10 aggregates. 29 tests passed, one offline cache warning. E09C running python -m research.seed_report 2, verify receipts then score 192 objects under results/pilot-compiled-v1/supplement. Resume same command.

- E09C Verified 100 jobs and 22 reference comparisons. 2400 updates, 0 failed training arcs, 0 failed forecast endpoints.

- E09C Evaluating cosmos1408 on 64 additional IDs. Resume via python -m research.seed_report 2.

- E09C cosmos1408 complete. 50 cases matched across five seeds, all four variants and SGP4.

- E09C Evaluating fengyun on 64 additional IDs. Resume via python -m research.seed_report 2.

- E09C fengyun complete. 36 cases matched across five seeds, all four variants and SGP4.

- E09C Evaluating both2009 on 64 additional IDs. Resume via python -m research.seed_report 2.
- F07 planning while forecasts run. python -m research.area2_report will validate results/area-v2 and produce report/coverage.csv, common.csv, contrasts.csv and areas.csv. Contrast each proposal against energy, scalar, shared, original encoder, joint, fixed and SGP4 on pairwise intersections. Include guarded scalar control. Keep failures in coverage.

- E09C both2009 complete. 49 cases matched across five seeds, all four variants and SGP4.
- E09C complete. 135 of 192 all-method matches (50/36/49). Maximum seed-0 score discrepancy 0.00493 m. Joint event median below fixed on 4/5, 5/5 and 5/5 seeds. Results in results/pilot-compiled-v1/supplement/complete.json. F07 audit script and methods in SEED_AND_ENCODER_STUDY.md prepared. F08 next generate comparison panels with python -m research.area2_plot after F07.
- F07b after the main report, run python -m research.area2_specificity on the existing 48 validation objects. Swap fitted multiplier distributions within each cloud, keeping each target grid tied to its own prior. Compare exact expected reassignment cost and 5,000 shuffle draws to assigned cost, with no retraining or model selection. Output results/area-v2/report/specificity.csv. F08 follows.
- F04 complete results/area-v2/evaluation/complete.json n=806. All eight methods scored all cases. Prior replay passed. Median V2 vs 4x (km) CZ-6A 427.26 vs 495.38, NOAA 373.63 vs 373.54, Yunhai 4855.88 vs 4752.12. Awaiting F06 guard and F05 scoring. No tuning on these results.
- F07 tests/test_area2_analysis.py passed 5/5. Checks fit-only normalization, padding and permutation invariance, guarded area, paired median estimands, exact shuffle expectation and duplicate rejection. Drafting section 12 from E09C.
- E09C section 12 added to PAPER_DRAFT.md. Section 13 methods and Resurs limitations saved. F06 and F05 remain in progress. F07, F07b then F08 follow.
- F06 guard complete. Running python -m research.area2_holdout score. Resume the same command under results/area-v2/holdout.
- F07 join now verifies per-object integration checkpoints, clipped areas, error values, holdout IDs, chronology and table SHA-256 digests. F08 notebook cells and architecture, protocol, execution and provenance notes saved. Validate notebook after F08 plotting.
- F06 806/806 guarded forecasts in both arms. Guarded scalar outperformed unguarded V2 on CZ-6A, median 367.60 km vs 427.26. F05 scoring active. Independent F06a numerical diagnostic for F04, python -m research.area2_steps, first eight SHA-256 ranked IDs in each F04 event, both V2 and scalar, 60/30/15 s, same 30d labels and daily endpoints. Save results/area-v2/steps by ID and compare positions, replay and win direction. This extends the earlier three-day convergence checks. F07 waits for both.
- F06a finished all 48 trajectories. Median 60 vs 15 s discrepancy 28.0 m, maximum 1344.65 m. No winner change across 24 pairs. See results/area-v2/steps/complete.json. F05 32/95 complete, replay with python -m research.area2_holdout score. F07 next.
- F06b post hoc sensitivity prompted by NOAA-17 median gap 0.09 km and sampled step discrepancy up to 0.85 km there. Reuse 8 checked NOAA IDs and extend 60/30/15 s runs to remaining 98 in results/area-v2/noaa-steps. python -m research.area2_noaa 3. No new model selection. F07 after both F05 and F06b.
- F08 planned python -m research.area2_paper after plot to generate manuscript tables from checked outputs. Validate table counts and all links, then run notebook and test suite. No other tuning.
- F06b complete 106/106 pairs at 60/30/15 s. Learned minus scalar median differences +0.08746/+0.09333/+0.08745 km, 5 wins each, zero flips. results/area-v2/noaa-steps/complete.json. F05 >64/95. F07 through F08 scripts prepared, execute after F05.
- F08a running python -m pytest -q tests with PYTHONPATH=.deps. Keep test log results/area2-tests.log. F05 continues independently.
- F08a complete 34 tests passed. One Astropy remote cache permission warning, offline evaluation unaffected. Final F08b verify notebook, manuscript and receipts via python -m research.verify_area2 after F07, F07b, F08.
- F05 complete 95 matched JSONs, holdout/complete.json n=95, zero energy failures. F07 running python -m research.area2_report.
- F07 complete 901/901 intersection across ten methods. No test integration failures. Three failed training candidates recorded. Running F07b python -m research.area2_specificity.
- F07b complete. 46/48 most probable multiplier 4x. Assigned grid cost beat mean random reassignment in two of three clouds. F08 python -m research.area2_plot.
- F08 comparison PNG and PDF saved. Running python -m research.area2_paper.
- F08 tables and narrative saved, figure checked visually and left panel ticks corrected. F08b rerender, verify and run notebook.

- F08b done. 148 local Markdown links, 8 executed notebook code cells, saved report hashes, audit receipts and generated tables verified. Noninteractive Matplotlib warnings reflect the headless validation backend. No external submission or Planner updates.

## Historical resume point Ã‚Â· after E09C and F08

Read SEED_AND_ENCODER_STUDY.md and PAPER_DRAFT.md sections 12Ã¢â‚¬â€œ14. All seeds 0Ã¢â‚¬â€œ4 and all ten aggregates are complete in results/pilot-compiled-v1. Do not restart the pilot or confuse it with the smaller reference under results/pilot. Fit checkpoints, the 901 forecast comparisons, 30-day numerical checks and report are under results/area-v2. All 34 tests passed. The only test warning concerned Astropy remote cache access.

1. On resumption in Z:\Major PowerShell set $env:PYTHONPATH='.deps' and $env:MPLBACKEND='Agg'. Run python -m research.verify_area2. If anything fails, address the first mismatch using the saved manifests and replication commands. Preserve the frozen outputs.
2. Recheck E06 for newly supplied physical reference data. Still blocked by lack of independent density or area calibration. Never use later TLEs as physical area measurements. If blocked, proceed to the independent next experiment.
3. G01 next scientific unit. Freeze a protocol in a new file and output tag for a wider scalar search, matched training budgets and context-only versus time-series ablation. The 4Ãƒâ€” boundary was favoured for 46/48 validation objects. Select settings on training data only, accounting for the already examined validation set. Reserve a fresh confirmation cohort before final evaluation. The four reported later groups are exploratory for any further tuning. Save exact commands, hashes and split counts before fitting. No G01 run has started.
4. G02 after G01. Run the matched controls and encoder fits sequentially with per-seed checkpoints. Only then compare frozen models. Preserve failures and report both event medians and individual changes. Keep ensemble calibration, force sensitivity and independent tracking validation separately open.
5. E10 still needs full-text source and claim verification, reproducibility on a second install, team review, venue choice and authorization for any external submission or Planner update. The paper is an internal draft.

## H series Ã‚Â· SGP4 correction and uncertainty
- H00 complete. Rechecked F08 (148 links, 8 notebook cells) and data/raw. E06 still lacks independent calibration. User approved prioritizing adaptive SGP4 and uncertainty. G01/G02 wider standalone encoder experiments above remain deferred, not completed. Preserve all old results and reserve any newly supplied event for confirmation.
- H01 freeze prospective rolling-origin analysis in ADAPTIVE_SGP4.md. H02 prepare and audit timed features, H03 fit frozen correction and risk model, H04 sequential evaluation, H05 manuscript and tests. Checkpoint each step. Use results/adaptive-sgp4-v1 exclusively.
- H01 complete ADAPTIVE_SGP4.md. H02 next python -m research.rolling_sgp4 prepare. Hash four results/*-426d/elements.csv inputs, weather and code. Cache group features, attrition and splits before fitting.
- H02 complete results/adaptive-sgp4-v1/prepared.json. 739 fit rows, 844 nominal calibration and 5,414 test rows. Pre-fit global clock audit identifies two early Resurs windows overlapping other groups. H03 exclude every calibration window starting before last fit label plus five days, preserve audit and use only earlier eligible calibration windows for calibration gating. No test outcomes used. python -m research.rolling_fit.

- H03 history fit saved at results\adaptive-sgp4-v1\history.joblib using 739 rows.

- H03 enhanced fit saved at results\adaptive-sgp4-v1\enhanced.joblib using 739 rows.

- H03 scale fit saved at results\adaptive-sgp4-v1\scale.joblib using 739 rows.
- H03 complete. Global embargo also removes NOAA day 260 (112 rows) alongside Resurs days 260 and 300 (140). 592 calibration pairs remain. H04 python -m research.rolling_eval. Save per-window decisions before scoring, then per-row forecasts, coverage and radius diagnostics.
- H04 complete. 5,414 forecast pairs across 736 IDs, 592 calibration pairs. Primary adaptive result negative (257.41 vs 222.38 km). Frozen radius raw coverage 92.19%, median 1048.6 km vs constant 2019.98. H05a post hoc uncertainty audit python -m research.rolling_audit. Compare frozen history-only quantile tree and a simple B-star proxy, conditional coverage, temporal stability and tolerance-based ties. No changes to H04 policy.
- H05a complete. Replayed 6,006 scored forecasts, selections and scales. Constant vs frozen SGP4 radius quantile loss 353.94 vs 236.74 km. Coverage varied 55.5Ã¢â‚¬â€œ99.4%. Exploratory worst-decile recall 291/545 frozen, 298/545 history-only. H05b python -m research.rolling_figure and tests. H05c paper and handoff next.
- H05a2 before figure. Exploratory issuance check python -m research.rolling_rank. At each CZ-6A cutoff predict radius at exactly +30 days with no future target epoch, include eligible histories without labels, rank top ceil(10%) of issued forecasts by frozen scale, history-only, low altitude and absolute B-star. Assess only after saving blinded ranks, count absent labels, report capture of worst decile among observed errors. No retraining.
- H05a2 first issuance run stopped on an eligible history with failed propagation. Preserve issuance/. New issuance-v2 records failures as abstentions and reports them outside the ranking denominator. Check which of those histories later had labels. Rerun python -m research.rolling_rank.
- H05a2 complete issuance-v2. 5,667 eligible histories, 9 unavailable forecasts, 5,658 ranked before label join, 244 without matched outcomes. 570 slots captured 277/545 for frozen scale, 283 history, 263 low altitude, 307 absolute B-star. H05a3 post hoc same-budget one-variable controls for absolute B-star and altitude, python -m research.rolling_simple. H05b figure and tests then H05c handoff.
- H05a3 complete. Absolute B-star-only tree quantile loss 247.67, altitude-only 782.89. H05b python -m research.rolling_figure and python -m pytest -q tests.
- H05b plot saved and inspected windows.png and windows.pdf. Testing chronology, selection, radius quantiles and cutoff handling. python -m pytest -q tests.
- H05b complete 39 passed, one offline Astropy cache warning. H05c integrate manuscript, notebook, reproduction and audit links. Run python -m research.verify_area2 and replay pipeline.
- H05c draft section 14, ROLLING_RESULTS.md, notebook and README saved. Checkpoint replay in sequence, log results/adaptive-sgp4-v1/replay.log.
- H05 replay passed research.rolling_sgp4.
- H05 replay passed research.rolling_fit.
- H05 replay passed research.rolling_eval.
- H05 replay passed research.rolling_audit.
- H05 replay passed research.rolling_rank.
- H05 replay passed research.rolling_simple.
- H05 replay passed research.rolling_figure.
- H05 replay passed research.verify_area2.

## Historical resume point Ã‚Â· H06 after rolling SGP4 study

H01Ã¢â‚¬â€œH05 complete. All saved stages replayed successfully. 39 tests passed with one Astropy remote cache warning. 177 local links verified and all 9 code cells executed headlessly. Read ROLLING_RESULTS.md, ADAPTIVE_SGP4.md and PAPER_DRAFT.md section 14. Primary adaptive position comparison failed. Improved pooled quantile loss needs replication. Do not assume operational coverage. Use results/adaptive-sgp4-v1/issuance-v2 for rankings. No running commands.

1. Recheck the workspace in PowerShell with $env:PYTHONPATH='.deps', $env:OMP_NUM_THREADS='1', $env:OPENBLAS_NUM_THREADS='1', $env:MPLBACKEND='Agg'. Run python -m research.rolling_audit and python -m research.verify_area2. Recheck E06 for independent physical data and leave it open if absent.
2. H06 next bounded unit. Inventory unused debris groups by SATCAT name and launch from data/raw/space-track/satcat.csv before looking at any forecast errors. Verify membership, event dates and archive coverage. Freeze the choice, minimum eligibility and temporal split in a new protocol. Require calibration labels plus five days to precede every new origin. Keep one confirmation group untouched. If unavailable, document the exact missing input. No H06 runs started.
3. H07 replicate the frozen error-radius and position models on the selected new group with raw SGP4, constant radius, absolute B-star, altitude, history and abstention controls. Report window-level coverage and loss, matched errors, missing labels and review ranking under a fixed budget. Preserve negative results. Only consider fresh model development separately after replication.
4. G01/G02 remain deferred under the revised priority, including matched budgets and a wider scalar search. Separate unfinished questions include cloud-level dispersion, independent tracking accuracy and empirical coverage under changing weather. E10 source review, second installation, team review and external authorization remain open. Do not silently skip these.
- H06a starting python -m research.rolling_audit then python -m research.verify_area2. Inventory archives before choosing events. B-star work follows H07.
- H06a passed 5,414 test and 592 calibration replays, 177 links and 9 notebook code cells. E06 still blocked on independent physical data. H06b python -m research.confirm_inventory, output results/confirm-v1/inventory.csv.

- H06b annual extract results\confirm-v1\tle2022.txt.csv saved with hashes. Resume python -m research.confirm_inventory.
- H06b inventory and CONFIRM_PROTOCOL.md saved before scoring. NASA dates and launch IDs checked. H06c python -m research.confirm_times after annual extraction. NOAA 16, Cosmos 1275 and Fregat primary. DMSP timing only pending H07.

- H06b annual extract results\confirm-v1\tle2023.txt.csv saved with hashes. Resume python -m research.confirm_inventory.
- H06c complete. All nine windows meet thresholds in all four groups. 6765 H07 timing matches, 1395 reserved. 142735 same-epoch duplicates excluded. No new download required. H07a run python -m research.confirm_eval primary. Save blinded ranks per group before scoring windows. Resume identical command.

- noaa16 nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- noaa16 evaluation complete. 3384 pairs in results\confirm-v1\noaa16\evaluation.

- cosmos1275 nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- cosmos1275 evaluation complete. 2678 pairs in results\confirm-v1\cosmos1275\evaluation.

- fregat nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- fregat evaluation complete. 703 pairs in results\confirm-v1\fregat\evaluation.
- H07a complete 6765/6765 timing matches scored. H07b inspect coverage, verify pooled metrics and rank denominators, save results. DMSP outcomes untouched.
- H07b complete. python -m research.confirm_check primary replayed all 6765 raw errors directly from TLE pairs, checked time embargo, rank hits and quantile losses. results/confirm-v1/primary.csv. Frozen loss improved in three groups. Adaptive discrepancy changes -11.68%, +9.53%, -0.065%. H07 complete. H08 freeze B-star combination now before DMSP.
- H08a BSTAR_PLAN.md frozen. python -m research.confirm_blend to save DMSP blinded rank fusion and calibration factor then evaluate. python -m research.confirm_check reserved for verification.

- dmsp13 nine issuance files frozen before reference join. Resume python -m research.confirm_blend

- dmsp13 evaluation complete. 1395 pairs in results\confirm-v1\dmsp13\evaluation.

- H08b blended radii and review ranks saved. Check research.confirm_check reserved.
- H08b verified 1395 DMSP pairs. Adaptive -12.61%. Fusion 93 hits vs B-star 98, enhanced 82. Blended quantile loss 302.64 vs enhanced 296.03 and B-star 395.59. No fusion advantage over best component. H08c run python -m research.confirm_report for descriptive diagnostics, confirmation figure and summary. H08d tests and manuscript.
- H08c additional diagnostic specified after scores. Recompute policy using raw, smooth and consensus only, unchanged past-window gate. Compare to full policy. Keep primary outcomes and identify as post hoc.
- H08c complete. results/confirm-v1/gate.csv and transfer.png/pdf checked. No-ML policy had lower median in three groups and tied in Fregat. H08d add tests and reporting. python -m pytest -q tests.
- H08d tests passed 43/43, nonfatal Astropy cache warning. Updating manuscript, reproduction guide and notebook. Final verification python -m research.verify_area2 and checkpoint replay.
- H08d checkpoint replay passed confirm_inventory.
- H08d checkpoint replay passed confirm_times.

- noaa16 nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- noaa16 evaluation complete. 3384 pairs in results\confirm-v1\noaa16\evaluation.

- cosmos1275 nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- cosmos1275 evaluation complete. 2678 pairs in results\confirm-v1\cosmos1275\evaluation.

- fregat nine issuance files frozen before reference join. Resume python -m research.confirm_eval primary

- fregat evaluation complete. 703 pairs in results\confirm-v1\fregat\evaluation.
- H08d checkpoint replay passed primary.
- H08d checkpoint replay passed check1.

- dmsp13 nine issuance files frozen before reference join. Resume python -m research.confirm_blend

- dmsp13 evaluation complete. 1395 pairs in results\confirm-v1\dmsp13\evaluation.

- H08b blended radii and review ranks saved. Check research.confirm_check reserved.
- H08d checkpoint replay passed confirm_blend.
- H08d checkpoint replay passed check2.
- H08d checkpoint replay passed confirm_report.

- H08d completed paper section 15, abstract, conclusion, notebook, protocols and reproduction guide. Replayed annual checkpoints, coverage, forecasts, checks, blends and figure successfully. All 43 tests passed with one offline Astropy cache warning. 222 local links and 10 notebook code cells verified.

## Historical resume point Ã‚Â· after H06Ã¢â‚¬â€œH08

Read CONFIRM_RESULTS.md then CONFIRM_PROTOCOL.md and BSTAR_PLAN.md. All four groups have now informed the analysis. Do not present them as fresh confirmation data in new experiments. Results under results/confirm-v1 are complete. No data downloads needed for H06Ã¢â‚¬â€œH08. Do not rerun training. Recheck with PYTHONPATH=.deps, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MPLBACKEND=Agg. Run python -m research.confirm_check primary then python -m research.confirm_check reserved and python -m research.verify_area2.

1. Recheck E06 for independent tracking or drag references. None supplied to date. Keep physical-validation claims open.
2. H09 next research unit. Freeze a future-calendar test of simple B-star phase smoothing, no-ML selection, history-only uncertainty and enhanced radius. Keep explicit controls and report conditional coverage. Check for data/raw/space-track/tle2024.txt.zip. This optional archive enables a full later calendar year alongside late 2023 prefix records. If unavailable, document the dependency and proceed with independent work. Do not use the same group in another year as evidence of an unseen event.
3. Independently investigate why Fregat failed nominal coverage. Audit eccentricity, perigee, tracking gaps, invalid histories, missingness and calibration support using existing data before designing a new method. Avoid treating magnitude of B-star as physical area. A future experiment must separate model selection from confirmation.
4. G01/G02 matched-budget encoder ablations and expanded training-only scalar search remain deferred. E10 still requires source review, independent installation, team review, venue selection and authorization for external actions. No paper submitted.
- H09a found new TLE archives 2018, 2019, 2024, 2025 in data/raw/space-track. Rechecking H07 primary, reserved and notebook in order. E06 independent physical reference remains absent.
- H09a complete rechecks (8160 raw, 222 links, 10 cells). Four ZIPs opened, nested 2025 filename recognized. H09b python -m research.calendar_extract. Checkpoint compressed annual subsets and SHA256 receipts under results/calendar-v1. Use H06 membership. No errors examined.
- H09b 2024/25 receipts complete. Both older extracts stopped on 68-column line 2. Inspected exact rows (2018 index 7283, 2019 index 19651). Keep original .part files and source stamps. H09b2 python -m research.calendar_archives resumes complete years, counts legacy checksum omissions, rejects truncated orbital fields.

- H09b2 2018 {'first_lines': 8821291, 'missing_checksum': 270082, 'selected': 427540, 'orphan': 0}. Resume python -m research.calendar_archives.

- H09b2 2019 {'first_lines': 7885065, 'missing_checksum': 205637, 'selected': 376559, 'orphan': 0}. Resume python -m research.calendar_archives.

- H09b2 2024 verified. Resume python -m research.calendar_archives.

- H09b2 2025 verified. Resume python -m research.calendar_archives.
- H09c CALENDAR_PROTOCOL.md fixed. Calendar days 40Ã¢â‚¬â€œ320, historical 2018 training and 2019 calibration separate from H03. H09d python -m research.calendar_data. Audit all TLE fields and group-year availability, freeze features and labels before fitting.
- H09d interrupted before first group receipt. CSV writer used the first (absent) record as schema. Switched to full field union with data-inputs-v2 manifests, preserved failed partial files and log. Resume from annual pairs, then H09e python -m research.calendar_fit.

- H09d 2018 audit {'total': 427540, 'kept_ok': 151680, 'outside_year': 394, 'kept_absent': 264182, 'duplicate': 11284}. Resume python -m research.calendar_data.

- H09d 2019 audit {'total': 376559, 'kept_ok': 165448, 'outside_year': 395, 'kept_absent': 202124, 'duplicate': 8592}. Resume python -m research.calendar_data.

- H09d 2024 audit {'total': 512282, 'outside_year': 862, 'kept_ok': 371151, 'duplicate': 140265, 'after_decay': 4}. Resume python -m research.calendar_data.

- H09d 2025 audit {'total': 429659, 'kept_ok': 337365, 'duplicate': 92294}. Resume python -m research.calendar_data.
- H09d 14 group-years prepared, coverage.csv saved. H09e fitting isolated historical model now. python -m research.calendar_fit.
- H09e complete 6794 fit, 7169 calibration, 2019 constant radius 99.26 km. H09f run python -m research.calendar_eval. 2024Ã¢â‚¬â€œ25 both frozen, 11062 later matches.

- H09f 2018 noaa16 complete, 3024 pairs. Resume python -m research.calendar_eval.

- H09f 2018 cosmos1275 complete, 2367 pairs. Resume python -m research.calendar_eval.

- H09f 2018 dmsp13 complete, 1403 pairs. Resume python -m research.calendar_eval.

- H09f 2019 noaa16 complete, 3300 pairs. Resume python -m research.calendar_eval.

- H09f 2019 cosmos1275 complete, 2376 pairs. Resume python -m research.calendar_eval.

- H09f 2019 dmsp13 complete, 1493 pairs. Resume python -m research.calendar_eval.
- H09f initial six historical receipts saved. First 2024 window saved. Second stopped on missing raw scale column required by rolling calibration. Preserve initial code and manifest. Recover scale from saved frozen radius divided by the historical calibration factor and verify against frozen predictions. Resume unchanged comparisons on eval-inputs-v2.

- H09f 2024 noaa16 complete, 2559 pairs. Resume python -m research.calendar_eval.

- H09f 2024 cosmos1275 complete, 2169 pairs. Resume python -m research.calendar_eval.

- H09f 2024 fregat complete, 436 pairs. Resume python -m research.calendar_eval.

- H09f 2024 dmsp13 complete, 931 pairs. Resume python -m research.calendar_eval.

- H09f 2025 noaa16 complete, 1976 pairs. Resume python -m research.calendar_eval.

- H09f 2025 cosmos1275 complete, 2005 pairs. Resume python -m research.calendar_eval.

- H09f 2025 fregat complete, 344 pairs. Resume python -m research.calendar_eval.

- H09f 2025 dmsp13 complete, 642 pairs. Resume python -m research.calendar_eval.
- H09f complete all 14 groups. Verified origin scale from every later-window model prediction against stored frozen radius within 1e-12. H09g python -m research.calendar_report to audit receipts, tabulate and plot paired results. Fregat diagnostics follow.
- H09g calendar_report verified saved score hashes, window choices and pooled metrics. Outputs positions.csv, radii.csv and comparison.png/pdf. H09h python -m research.fregat_audit. Audit H07 + later Fregat tracking intervals, geometry, support, failures and missingness.
- H09h complete H07, 2024 and 2025 Fregat checks. 767/780 later cases above calibration eccentricity maximum. Gap and perigee strata saved. H10 post hoc follow-up after H09 results. Compare fixed previous-period per-group 90% radius and ratio recalibration of the frozen tree to original frozen scale. For 2024 use H07 only, for 2025 use 2024 only. No pooling or updating during target year. Include all groups, evaluate full and previously unseen IDs separately. Keep five-day embargo, no claim of independent confirmation. python -m research.calendar_recalibrate.
- H10 exploratory complete. Lower quantile loss in seven of eight group-years. Fregat coverage 90.1 and 91.3%, but Cosmos 2025 fell to 78.5%. New IDs vs prior period too sparse. H11 verification and documentation. python -m research.calendar_verify, pytest, notebook verification.

- H11 raw replay {'year': 2018, 'n': 6794, 'both_checksums': 1152, 'max_difference_km': 9.094947017729282e-13}

- H11 raw replay {'year': 2019, 'n': 7169, 'both_checksums': 1189, 'max_difference_km': 9.094947017729282e-13}

- H11 raw replay {'year': 2024, 'n': 6095, 'both_checksums': 6095, 'max_difference_km': 3.637978807091713e-12}

- H11 raw replay {'year': 2025, 'n': 4967, 'both_checksums': 4967, 'max_difference_km': 1.8189894035458565e-12}
- H11 verified raw forecasts 6794 + 7169 + 6095 + 4967. All 11062 later matches have both checksums. Running python -m pytest -q tests. H11b integrate results and verify notebook.
- H11 tests 46 passed, one nonfatal Astropy cache warning. H11b writing CALENDAR_RESULTS.md, paper, notebook and provenance. Final checks python -m research.verify_area2.

- H11b completed PAPER_DRAFT.md section 16, abstract and conclusion, CALENDAR_RESULTS.md, notebook and reproduction docs. 249 local links resolved and all 11 code cells ran. Headless plotting warnings expected. No downloads needed for H09Ã¢â‚¬â€œH11 and no external submission.

## Historical resume point Ã‚Â· after H09Ã¢â‚¬â€œH11

Read CALENDAR_PROTOCOL.md and CALENDAR_RESULTS.md. All four archives are processed with per-year and per-window receipts under results/calendar-v1. Use research.calendar_archives rather than the earlier strict reader. Keep original partials for provenance. The new annual data and evaluation manifests have v2 suffixes. The original models and H06Ã¢â‚¬â€œH08 outputs remain unchanged.

1. From Z:\Major PowerShell set $env:PYTHONPATH='.deps', $env:OPENBLAS_NUM_THREADS='1', $env:OMP_NUM_THREADS='1', $env:MPLBACKEND='Agg'. Run python -m research.calendar_verify followed by python -m research.verify_area2. Check for new independent tracking or physical scale records for E06. Annual TLEs do not meet that requirement.
2. H12 next bounded unit. Before additional fitting, freeze an independent test of prior-period calibration on unused launch groups. Inventory groups with enough paired history in both 2024 and 2025 and verify breakup association. Preserve holdouts and use only 2024 labels for recalibration. Keep previously examined forecasts out of the confirmation group. If no suitable independent group exists, record the actual blocker. No H12 selection or scoring yet.
3. Compare frozen history, enhanced, local constant and adjusted radii with a simple B-star baseline. Check tails, minimum window coverage, score by eccentricity and perigee, absence of later matches and repeated IDs. The exploratory adjustment improved loss in seven of eight cases but reduced Cosmos 1275 coverage to 78.5% in 2025. Do not describe it as generally calibrated. Include a sensitivity analysis for missing checksums if relying on historical training.
4. G01/G02 remain deferred under the revised priority. E10 still requires literature and source review, independent installation, team review and authorization before external action. No running sessions.

- H11 raw replay {'year': 2018, 'n': 6794, 'both_checksums': 1152, 'max_difference_km': 9.094947017729282e-13}

- H11 raw replay {'year': 2019, 'n': 7169, 'both_checksums': 1189, 'max_difference_km': 9.094947017729282e-13}

- H11 raw replay {'year': 2024, 'n': 6095, 'both_checksums': 6095, 'max_difference_km': 3.637978807091713e-12}

- H11 raw replay {'year': 2025, 'n': 4967, 'both_checksums': 4967, 'max_difference_km': 1.8189894035458565e-12}
- H12a prior calendar and review checks replayed. Existing 2024 and 2025 archives are available. Frozen H12_PROTOCOL.md before cohort screening. H12b next research.h12 prepare, timing-only inventory with per-year receipts.

- H12b 2024 extraction and CRC verified.

- H12b 2025 extraction and CRC verified.

- H12b timing screen complete. Selected ['sl14', 'centaur', 'amc14'].
- H12b complete. 2025 timing IDs SL-14 92, Centaur 96, AMC-14 57. Arabsat 26 failed minimum of 30. 175012 unique element pairs retained across both years. H12c run python -m research.h12 2024.

- H12 2024 sl14 scored 622 pairs.

- H12 2024 centaur scored 420 pairs.

- H12 2024 amc14 scored 270 pairs.
- H12c finished. 2024 calibration receipts written before forecast scoring. H12d python -m research.h12 2025.

- H12 2025 sl14 scored 569 pairs.

- H12 2025 centaur scored 340 pairs.

- H12 2025 amc14 scored 180 pairs.
- H12d finished. H12e python -m research.h12_report to verify embargo, replay raw scores and tabulate methods.
- H12e complete. 1312 calibration and 1089 test positions independently replayed. Adjusted loss lower than frozen and local constant in all groups. AMC-14 coverage fell to 86.7%. H12f tests and paper updates.

- H12f complete. Added H12_RESULTS.md and manuscript Section 17. All 46 tests passed, with one offline Astropy cache warning. Verified 258 local links and ran all 11 notebook code cells. Raw replay reproduced all 2,401 discrepancies across the calibration and test years.

## Historical resume point Ã‚Â· after H12

Read H12_PROTOCOL.md and H12_RESULTS.md. Completed outputs and receipts are under results/h12-v1. From Z:\Major with PYTHONPATH=.deps, run python -m research.h12_report to recheck the embargo, read the score receipts and replay the raw SGP4 comparisons. The optional full sequence is in H12_RESULTS.md. The supplied archives suffice for H12. SL-14, Centaur and AMC-14 were used in the H12 forecasts. Arabsat timing counts were inspected only.

The next documented research phase is H13. Use H12 alongside the earlier Fregat audit to define an orbital-regime-aware calibration experiment. Account for AMC-14 coverage of 86.7%, SL-14's larger loss gain and only 17 test rows from IDs absent in 2024. Reserve fresh launches or later periods before tuning. E06 independent physical validation, G01/G02 and E10 paper review remain open.
- H13a H12 replay passed. H13_PROTOCOL.md frozen. H13b python -m research.h13 prepare, independent annual extractions and timing screen under results/h13-v1.

- H13b 2024 extraction receipt verified.

- H13b 2025 extraction receipt verified.

- H13b timing screen complete. Selected ['agena', 'delta', 'sl16', 'ablestar', 'centaur14', 'ariane', 'pegasus'].
- H13b found 573 SATCAT entries with fewer than five digits. Initial H12 extraction assumed five-digit IDs. Preserve h13-v1 inventory only and rerun before scoring in h13-v2 with canonical zero padding.

- H13b 2024 extraction receipt verified.

- H13b 2025 extraction receipt verified.

- H13b timing screen complete. Selected ['agena', 'delta', 'sl16', 'ablestar', 'centaur14', 'ariane', 'pegasus'].
- H13b corrected timing inventory saved. H13c running python -m research.h13 2024 and python -m research.h13_geometry freeze.

- H13 2024 agena scored 1815 pairs.

- H13 2024 delta scored 1434 pairs.

- H13 2024 sl16 scored 1113 pairs.

- H13 2024 ablestar scored 1352 pairs.

- H13 2024 centaur14 scored 220 pairs.

- H13 2024 ariane scored 197 pairs.

- H13 2024 pegasus scored 334 pairs.

- H13c sealed 2024 factors and geometry implementation before 2025 evaluation.
- H13d running python -m research.h13 2025. Resume by group from receipts.

- H13 2025 agena scored 1653 pairs.

- H13 2025 delta scored 1265 pairs.

- H13 2025 sl16 scored 952 pairs.

- H13 2025 ablestar scored 1272 pairs.

- H13 2025 centaur14 scored 161 pairs.

- H13 2025 ariane scored 151 pairs.

- H13 2025 pegasus scored 281 pairs.
- H13d completed 2025 forecasts. 49 tests passed, one offline cache warning. H13e python -m research.h13_report checks raw forecasts, intervals, 5000 paired object bootstraps and strata.

- H13e 2024 verified 6465 raw errors.

- H13e 2025 verified 5735 raw errors.
- H13e verified 12200 comparisons, all seven joint loss differences negative. Mean loss 165.92 to 149.72. Coverage outcomes mixed. H13f manuscript, plot, handoff, links.

- H13f completed H13_RESULTS.md, paper section 18 and comparison.png/pdf, verified 272 links and 11 notebook code cells. All 49 tests passed with one Astropy cache warning. No further downloads required for H13.

## Current resume point Ã‚Â· after H13

Read H13_PROTOCOL.md and H13_RESULTS.md. Use results/h13-v2, which corrected the initial catalogue ID padding issue before forecasting. Run python -m research.h13_report with PYTHONPATH=.deps to replay all 12,200 raw errors. Reproduction commands in the report. Treat all seven launches as examined.

H14 next under the proposed roadmap. Review the existing H08 B-star combination, H13 window failures and previous H12 controls before defining a new comparison. Reserve fresh groups or later data before any further tuning. Joint geometry lowered mean loss by 9.8%, while the mean window minimum fell 4.0 points. Eccentricity alone had the smallest mean absolute coverage gap among the geometry variants. E06, G01/G02 and E10 remain open. No active commands.

## H14 completed
- [x] H14a Reviewed H08 and H13, fixed H14_PROTOCOL.md and eight new launch groups in research/h14.py.
- [x] H14b Run python -m research.h14 prepare with PYTHONPATH=.deps. Resume same command on interruption. Then score 2024, freeze residual models and guards, score 2025, replay and document.


- H14b 2024 extraction receipt verified.

- H14b 2025 extraction receipt verified.

- H14b timing screen complete. Selected ['ops', 'delta73', 'thorad', 'cz4', 'sl8', 'cosmos970', 'titan', 'sl16b'].

- H14c Running python -m research.h14 2024. All eight passed. Retain small test windows and flag denominators.

- H14 2024 ops scored 732 pairs.

- H14 2024 delta73 scored 1276 pairs.

- H14 2024 thorad scored 872 pairs.

- H14 2024 cz4 scored 964 pairs.

- H14 2024 sl8 scored 656 pairs.

- H14 2024 cosmos970 scored 468 pairs.

- H14 2024 titan scored 137 pairs.

- H14 2024 sl16b scored 269 pairs.
- [x] H14c All 2024 scores saved. H14d run python -m research.h14_geometry freeze to lock both learners and guards.

- H14d 2024 models and cross-validated guards sealed. Next python -m research.h14 2025.
- [x] H14d Sealed geometry.json. H14e running python -m research.h14 2025 then python -m research.h14_report.

- H14 2025 ops scored 635 pairs.

- H14 2025 delta73 scored 1198 pairs.

- H14 2025 thorad scored 831 pairs.

- H14 2025 cz4 scored 812 pairs.

- H14 2025 sl8 scored 612 pairs.

- H14 2025 cosmos970 scored 496 pairs.

- H14 2025 titan scored 122 pairs.

- H14 2025 sl16b scored 251 pairs.
- [x] H14e 2025 tables complete. H14f raw replay and comparisons underway via python -m research.h14_report.

- H14f 2024 verified 5374 raw errors.

- H14f 2025 verified 4957 raw errors.
- [x] H14f Replayed all 10,331 errors. Sealed primary tables in results/h14-v1. B-star loss 90.45 km, coverage 88.63%. Guard failed absolute-gap criterion. H14g exploratory follow-up only, separate outputs. Then tests and paper.
- H14g Predefine two exploratory remedies after seeing primary scores. Pool 2024 out-of-fold ratios per launch and cap upward scale at 1.25. Separately apply sequential log-scale feedback from fully matured prior windows with gain 1 and cap 1.25. Compare both against unchanged bstar_ml. No parameter search.

- H14g exploratory sensitivity complete under results/h14-v1/exploratory.
- [x] H14g Feedback gap 1.15 points. H14h run pytest and verify_area2, then write H14_RESULTS.md and paper.
- [x] H14h 52 tests passed with one Astropy cache warning. H14i create figure, results and manuscript, then verify links and notebook.
- [x] H14i Results, figure and reproduction saved in H14_RESULTS.md and results/h14-v1. Integrating manuscript and checking documentation.

- [x] H14j README and PAPER_DRAFT section 19 updated. Verified 286 local links and executed all 11 notebook code cells headlessly. See results/h14-v1/tests.log for 52 passing tests.

## Current resume point after H14

Read H14_RESULTS.md and H14_PROTOCOL.md. All eight launches in research/h14.py are now examined. Keep results/h14-v1 and its exploratory subfolder separate. No download required. Primary B-star loss 90.45 km and coverage 88.63%. The guard failed the coverage criterion. Feedback is exploratory with coverage 89.42% and mean minimum 78.15%. Do not claim calibrated worst windows.

Proposed H15 next. Freeze feedback exactly as implemented in research/h14_followup.py before opening outcomes on unused launch groups. Exclude all previous launches and zero-padded IDs. Compare feedback, unguarded B-star and H12 scaling on matched rows with the same embargo. Check timing eligibility, severity and frequency of misses and sensitivity to sparse windows. Retain all failures. Use the existing archives first. E06, G01/G02 and E10 remain open.

## H15 validation
- [x] H15a Locked the 12 launch candidates, unchanged H14 feedback and one severity-based comparison in H15_PROTOCOL.md and research/h15_model.py.
- [x] H15b Run python -m research.h15 prepare. Resume the same command for verified archive extraction and timing eligibility. Existing 2024 and 2025 archives present.


- H15b 2024 extraction verified.

- H15b 2025 extraction verified.

- H15b timing complete. Eligible groups ['delta76', 'delta78', 'cosmos1823', 'cz4_90', 'nimbus', 'cosmos2499', 'pslv', 'agena69', 'cosmos839', 'cz3c'].
- [x] H15b Both archives verified. Ten groups eligible. USA 40 and Meteor excluded by timing screen. See results/h15-v1/inventory.csv.
- [x] H15c Run python -m research.h15 2024. Resume using per-group receipts.

- H15 2024 delta76 scored 1072 pairs.

- H15 2024 delta78 scored 945 pairs.

- H15 2024 cosmos1823 scored 366 pairs.

- H15 2024 cz4_90 scored 502 pairs.

- H15 2024 nimbus scored 378 pairs.

- H15 2024 cosmos2499 scored 132 pairs.

- H15 2024 pslv scored 262 pairs.

- H15 2024 agena69 scored 459 pairs.

- H15 2024 cosmos839 scored 425 pairs.

- H15 2024 cz3c scored 173 pairs.

- [x] H15d Freeze 2024 calibration, pool anchors and training sources via python -m research.h15_model. The H15 entry point reproduced the H14 OPS radii and feedback exactly.

- H15d Anchors and training sealed before 2025 scoring.

- [x] H15e Run python -m research.h15 2025 with the sealed inputs.

- H15 2025 delta76 scored 1009 pairs.

- H15 2025 delta78 scored 880 pairs.

- H15 2025 cosmos1823 scored 293 pairs.

- H15 2025 cz4_90 scored 468 pairs.

- H15 2025 nimbus scored 356 pairs.

- H15 2025 cosmos2499 scored 88 pairs.

- H15 2025 pslv scored 186 pairs.

- H15 2025 agena69 scored 424 pairs.

- H15 2025 cosmos839 scored 380 pairs.

- H15 2025 cz3c scored 109 pairs.

- [x] H15f Run python -m research.h15_report to replay the raw discrepancies and write coverage and loss tables.

- H15f Replayed 4714 comparisons for 2024.

- H15f Replayed 4193 comparisons for 2025.

- [x] H15g Audit window failures and leave-one-launch-out comparisons. Full test suite, report and manuscript next.

- [x] H15h Write report and manuscript. 53 tests passed. H14 feedback reproduces on ten fresh launches. Worst miss remains Nimbus. Generate figure with python -m research.h15_plot.

- [x] H15i Verified 297 local documentation links, executed all 11 notebook code cells, and retained the 53-test log and 8,907-row replay receipt. Updated README and manuscript.

## Current resume point after H15

Read H15_RESULTS.md and H15_PROTOCOL.md. All twelve H15 candidate launches were screened and must be excluded from future unused-launch cohorts. Ten were eligible. The fixed H14 rule reduced mean coverage gap from 5.12 to 3.14 points and windows below 80% from 13 of 79 to 8 of 79. The H15 miss-size rule returned 89.89% mean coverage, 3.10 points gap and 155.20 km loss. Its coverage-gap advantage over the original feedback was sensitive to which groups were included. Both methods missed severe windows. No download required for H15.

For the next study, investigate the concentration of misses on day 120 with development cohorts. Freeze any shared, time-varying predictor before a fresh temporal and launch-group holdout. Require all predictor information to be available at forecast origin. Retain the current methods as controls and report sparse or missing windows. E06, G01/G02 and E10 remain open.


## H16
All commands use PYTHONPATH=.deps, single OMP and OpenBLAS threads, Agg, results/h16-v1. Fixed H14 learner seed 42, deterministic diagnostics.
- H16a python -m research.h16_diagnose on H15 2025 scores and GFZ weather. Save diagnosis.csv and paired.csv before locking new test. Then screen fresh launches and staggered dates, calibrate, freeze, score, audit and document.
- [x] H16a H15 day 120 median age 2.23 days in affected groups. 210 matched IDs at all three dates. H16b save archive counts via python -m research.h16_gap and freeze test in H16_PROTOCOL.md.
- [x] H16b Verified archive thinning across H13-H15. H16c python -m research.h16 prepare on 2024/25 Space-Track files after freezing H16_PROTOCOL.md and h16_model.py. Use results/h16-v1/selected.json.
- H16c While extraction runs, test the effect of changing only the H14 learner age input to 0.3 days in the four affected H15 groups with python -m research.h16_age. Save age.csv as a diagnostic.

- H16b 2024 extraction verified.

- H16b 2025 extraction verified.

- H16b timing complete. Eligible groups ['delta77', 'cosmos1375', 'dmsp11', 'cosmos886', 'meteor8', 'meteor17', 'delta72', 'sl14_87', 'sl14_91'].
- [x] H16c Nine groups qualified. Age-only substitution did not restore coverage. H16d run python -m research.h16 2024 and python -m research.h16_model with receipt checks.

- H16 2024 delta77 scored 385 pairs.

- H16 2024 cosmos1375 scored 437 pairs.

- H16 2024 dmsp11 scored 255 pairs.

- H16 2024 cosmos886 scored 370 pairs.

- H16 2024 meteor8 scored 86 pairs.

- H16 2024 meteor17 scored 79 pairs.

- H16 2024 delta72 scored 243 pairs.

- H16 2024 sl14_87 scored 167 pairs.

- H16 2024 sl14_91 scored 243 pairs.
- [x] H16d 2024 calibration saved. H16e freezing pooled factors and training hashes in freeze.json.

- H16d Anchors and training sealed before 2025 scoring.
- [x] H16e Freeze verified. H16f python -m research.h16 2025 then python -m research.h16_report.

- H16 2025 delta77 scored 354 pairs.

- H16 2025 cosmos1375 scored 441 pairs.

- H16 2025 dmsp11 scored 223 pairs.

- H16 2025 cosmos886 scored 368 pairs.

- H16 2025 meteor8 scored 103 pairs.

- H16 2025 meteor17 scored 96 pairs.

- H16 2025 delta72 scored 244 pairs.

- H16 2025 sl14_87 scored 173 pairs.

- H16 2025 sl14_91 scored 244 pairs.
- [x] H16f Scores saved. H16g replay and produce macro.csv and complete.json.

- H16f Replayed 2265 comparisons for 2024.

- H16f Replayed 2246 comparisons for 2025.
- [x] H16g 4511 errors replayed and primary tables sealed. H16h python -m research.h16_timing for exploratory timing control using the geometric mean of the eight joint multipliers and seven circular shifts. Save sensitivity.csv. Then pytest and paper.
- [x] H16h Two of seven shifts outperformed the aligned rule. H16i python -m pytest -q tests with output in results/h16-v1/tests.log. Then plot, manuscript, links and handoff.
- [x] H16i 54 tests pass, one Astropy cache warning. H16j python -m research.h16_plot, write H16_RESULTS.md, update manuscript and run python -m research.verify_area2.

- [x] H16j H16_RESULTS.md, README, manuscript section 21 and figure saved. Verified 314 local links and 11 notebook cells. Primary complete.json and replay.csv under results/h16-v1.

## Current resume point after H16

Read H16_PROTOCOL.md and H16_RESULTS.md. Retire all twelve H16 candidates for future unused-launch screens. Nine qualified. The shifted 2025 dates overlap prior 30-day intervals. Combined coverage 88.17%, gap 3.15 points. Solar alone minimized loss. Removing day 260 reversed the combined advantage. No causal attribution for the archive thinning.

H17 proposed next. Check data/raw/space-track/tle2026.txt.zip for January through December 1 coverage. Verify clean weather coverage and extend from GFZ as needed in a versioned location. Freeze the H16 rules for a later-year test, retaining original feedback and a constant multiplier estimated in advance from H16. Reuse eligible cohorts for temporal transfer and label any additional unused launch screen separately. Preserve all receipts. E06, G01/G02 and E10 remain open.
- H17a Check Space-Track annual availability and prepare an unsent bulk-data request for the H16 eligible cohort. Use results/h16-v1/members.csv and selected.json.
- [x] H17a User could not locate 2026 in the annual folder. The listing was not independently readable. Space-Track documentation recommends bulk archives for many objects or long date ranges. Prepared results/h17-inputs/request.txt and norad-ids.txt for Contact Us, unsent. Verified H16 membership against freeze.json and selected 406 distinct IDs across nine eligible launches after excluding recorded decays before 2026. Actual 2026 availability remains unknown. Keep any subset export distinct from a complete annual ZIP. H17 temporal validation awaits an approved 2026 source. Existing project work can proceed independently.

- [x] H17b Space-Track Contact Us routes questions about available ephemerides to SPOC.SPACE.CustomerService@spaceforce.mil. ODR covers information outside normal offerings or redistribution. Request remains unsent.
- H17c Run python -m research.h17_diagnose on results/h16-v1 with .deps and single-thread OMP and OpenBLAS. Save results/h17-dev-v1/diagnosis.csv, paired.csv and weather.csv before model development. Then freeze a candidate, score additional dates, replay and document. 2026 pending.
- [x] H17c 186 common IDs, 104 covered at day 260 versus 168 and 174 at adjacent dates. Prior flux trough and subsequent rebound. H17d lock three staggered 2025 schedules and a peak-to-recent solar adjustment before scoring. python -m research.h17 freeze then python -m research.h17 score.

- H17d Model and schedules sealed. Next python -m research.h17 score.

- H17e 2025 delta77 scored 1086 pairs.

- H17e 2025 cosmos1375 scored 1312 pairs.

- H17e 2025 dmsp11 scored 709 pairs.

- H17e 2025 cosmos886 scored 1067 pairs.

- H17e 2025 meteor8 scored 270 pairs.

- H17e 2025 meteor17 scored 238 pairs.

- H17e 2025 delta72 scored 723 pairs.

- H17e 2025 sl14_87 scored 496 pairs.

- H17e 2025 sl14_91 scored 716 pairs.
- [x] H17e All nine score receipts present. H17f python -m research.h17 report for replay, per-schedule checkpoints and macro.csv. Resume same command.
- H17f First report stopped before metrics due to duplicate group column. Preserved original code and receipt under results/h17-dev-v1. Renamed only the output launch identifier to launch and updated the script digest. Reusing score receipts.

- H17f Schedule 25 complete with 2230 matched outcomes.

- H17f Schedule 35 complete with 2212 matched outcomes.

- H17f Schedule 45 complete with 2175 matched outcomes.
- [x] H17f 6,617 predictions replayed. Peak rule affected day 265 only, gap 4.19 to 4.07 points with higher loss. H17g exploratory follow-up after seeing shifted results. Run python -m research.h17_learn. Fit one absolute-error boosting model on H14 and H15 2024 residuals relative to frozen H14 B-star learning. Include flux variation and fragment features. Bound multiplier to [0.5,2] relative to training median. Recalibrate with 2024 H16 geometry then apply original feedback and the fixed H16 mean multiplier. Evaluate the same dates plus the original day 260. Save learned/ results. Retain failures. No parameter search.
- [x] H17g New learner worsened shifted gap to 5.76 points. Keep as negative result. H17h check weather through December 1 and prepare versioned inputs. Test model chronology and generate figure.
- [x] H17h All 311 weather dates needed for H16-style 2026 origins available. No weather extension required. H17i create and rehearse 2026 scoring with python -m research.h17_transfer rehearse on 2025, freeze 2025 anchors, compare 2025 replay to H16 outputs. Future run requires 2026 archive.
- [x] H17i All 2,246 H16 predictions reproduced across seven methods. Frozen 2025 anchors and constant in results/h17-transfer-v1/freeze.json. H17j python -m pytest -q tests, python -m research.h17_plot then manuscript and python -m research.verify_area2.

- [x] H17j 56 tests passed with one Astropy cache warning. 330 local links verified and 11 notebook cells executed. Verified all development and schedule complete.json hashes and transfer inputs. Manuscript section 22, H17_RESULTS.md and figure ready. Contact draft updated, unsent.

## Current resume point after H17 development

H17 temporal test remains open. Read H17_RESULTS.md first. Existing weather is sufficient. Await standard January through December 1, 2026 TLE history for the 406 IDs. Confirm format and coverage before running. Keep a subset distinct from the annual archive, adapt its importer if needed. For an annual archive use data/raw/space-track/tle2026.txt.zip and python -m research.h17_transfer run with PYTHONPATH=.deps and OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=1. Inspect results/h17-transfer-v1/inventory.csv, each timing status, replay and complete.json. Report any sparse dates and missing groups. Preserve the primary joint versus constant comparison in freeze.json. The rehearsal tested 2025 predictions only. No active commands.

Development runs in results/h17-dev-v1 reused overlapping dates. Peak correction helped the diagnostic failure but triggered on one shifted date. Additional ML fit worsened shifted loss. Retain both findings. E06, G01/G02 and E10 remain open.

## Pending work after H17
- [x] E06 inventory rechecked. data/raw/zenodo-density-files.json lists an HDF5 file only. No independent density, mass or area readings for matched objects. ESA conjunction training rows cannot supply that anchor. Physical calibration remains open. No 2026 TLE archive.
- G01 freeze G_PROTOCOL.md and python -m research.g_grid with .deps, single OMP and OpenBLAS threads. Use results/g-v1. Next G02 matched training, E10 checks, H18 uncertainty ML comparison. Preserve H17 inputs.

- G01 inputs sealed. 240 fit, 48 validation, 72 reserved. Building the fixed 8-factor grid.
- G01 grid ongoing. G02 code ready, waiting on grid-complete.json. E10 independent source verification during propagation. Check references 1, 2 and 8 and local reproduction environment.
- E06 resumed after literature review. Published Table 1 of doi:10.1029/2025AV002079 supplies independent ratios for 12388, 14483, 23278. Run python -m research.g_anchor using 2025 zip, fixed monthly intervals, first two calibrate and last tests. Results in results/g-anchor-v1. Independent of G selection.

- G01 grid.csv saved. Preparing held-out prefix features.

- G01 complete. G02 run python -m research.g_fit for five paired seeds and frozen evaluation.

- G02 context seed 0 complete, 120 epochs. results\g-v1\fit\context-0.pt

- G02 context seed 1 complete, 120 epochs. results\g-v1\fit\context-1.pt

- G02 context seed 2 complete, 120 epochs. results\g-v1\fit\context-2.pt

- G02 context seed 3 complete, 120 epochs. results\g-v1\fit\context-3.pt

- G02 context seed 4 complete, 120 epochs. results\g-v1\fit\context-4.pt

- G02 full seed 0 complete, 120 epochs. results\g-v1\fit\full-0.pt

- G02 full seed 1 complete, 120 epochs. results\g-v1\fit\full-1.pt

- G02 full seed 2 complete, 120 epochs. results\g-v1\fit\full-2.pt

- G02 full seed 3 complete, 120 epochs. results\g-v1\fit\full-3.pt

- G02 full seed 4 complete, 120 epochs. results\g-v1\fit\full-4.pt

- G02 decisions frozen. Scalar 4.0x. Evaluating 72 reserved IDs.
- E10 reproducibility: create isolated .repro-g environment using python -m venv .repro-g, install requirements-research.txt, run tests and H17 rehearsal without .deps.

- E06 sphere check complete. 12 windows, medians {'factor': 0.6798135637995182, 'original_abs_m': 334.0031791146316, 'adjusted_abs_m': 69.99197931186183}.

- G02 complete. Check summary.csv, individual.csv, choices.csv and training.csv.
- [x] G02 full 202.25 km vs 260.88 km scalar and 92.70 km SGP4. E06 same-period factor available. Run python -m research.g_audit to check lagged reference and clipping, verify grid receipts. H18 next.
- [x] G02 audit verified 10 model weights and 72 reserved decisions. E06 lagged scale improved 6 of 11 intervals. H18 run python -m research.h18 with .deps and one OMP/BLAS thread, results/h18-v1. Compare new model to frozen 1.093159 on shifted schedules and additional dates. E10 pip retry still installing.

- H18 direct learner fitted. Scoring day 50 schedule using cached H16 tracks.

- H17e 2025 delta77 scored 335 pairs.

- H17e 2025 cosmos1375 scored 416 pairs.

- H17e 2025 dmsp11 scored 207 pairs.

- H17e 2025 cosmos886 scored 333 pairs.

- H17e 2025 meteor8 scored 67 pairs.

- H17e 2025 meteor17 scored 60 pairs.

- H17e 2025 delta72 scored 223 pairs.

- H17e 2025 sl14_87 scored 146 pairs.

- H17e 2025 sl14_91 scored 225 pairs.

- H18 schedule 50 saved, 2012 pairs.

- H18 schedule 25 saved, 2230 pairs.

- H18 schedule 35 saved, 2212 pairs.

- H18 schedule 45 saved, 2175 pairs.

- [x] H18 four schedules saved and primary 2012 errors replayed. H17e log entries after H18 training are the shared scoring routine on H18. E10 isolated install succeeded. Run .repro-g/Scripts/python.exe -m pytest -q tests and -m research.h17_transfer rehearse without .deps. H18 paired audit next.
- [x] E10 second local install passed 56 tests and reproduced H16 seven-method predictions exactly. H18 audit python -m research.h18_audit using seed 42, repeat independently with .repro-g, verify primary and development metrics, dates and plot.
- [x] H18 audit reduced mean loss in 9/9 groups and all single-date omissions. Isolated refit and bootstrap exactly reproduced. G02 sensitivity: selecting by training mean of cloud medians favors 8x. Run python -m research.g_sensitivity on the same 72 IDs and keep primary unchanged.

- G02 alternative scalar 8.0x mean of medians 221.956 km.
- [x] G02 stronger 8x control 221.96 km. H18 next freeze independent companion using python -m research.h18_transfer rehearse. Keep H17 protocol fixed. E10 paper and source ledger follow.
- [x] H18 transfer rehearsal exactly reproduced 2012 blend predictions. Write G_RESULTS.md, H18_RESULTS.md, E10 verification notes and manuscript. Check source references, run python -m research.verify_area2 and tests.
- [x] E10 source ledger and revised manuscript saved. Run python -m research.verify_area2 and python -m pytest -q tests for closing checks.

- [x] Final checks. 353 local documentation links verified, 11 review notebook cells executed, 56 tests passed in each installation. Nonfatal Astropy cache warning. No commands running.

## Current resume point after H18

Read H18_RESULTS.md, G_RESULTS.md and E10_REVIEW.md. Preserve results/g-v1, results/g-anchor-v1, results/h18-v1 and all H17 receipts. G01/G02 complete on 72 within-cloud reserved IDs. H18 blend reduced primary loss 13.2% and development loss 6.6%, with worse average absolute coverage gaps. Do not claim improved calibration or new-year generalization. The fixed 1.093159 control and H16 comparison remain frozen.

1. H17 awaits 2026 TLE records. For an approved full archive check data/raw/space-track/tle2026.txt.zip for January through December 1. Treat any 406-ID subset as a separate input and adapt ingestion explicitly. Review H17_RESULTS.md. Use PYTHONPATH=.deps, OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=1, MPLBACKEND=Agg. Run python -m research.h17_transfer run first, verify inventory, raw replay, missing windows and complete.json.
2. Only after that run python -m research.h18_transfer run. Check results/h18-v1/transfer/complete.json and report blend versus fixed loss and coverage alongside H17. This additional comparison was frozen before the 2026 outcomes. Rehearsal on 2025 passed.
3. E06 still needs measured sizes or a validated mapping to a size-dependent prior and independent matched density or precise tracking for the debris clouds. Preserve same-period versus lagged scale limitations. E10 team review, venue selection and authorized college Planner changes or submission remain with authors. No message or external submission was sent. A fresh-event encoder test would need a genuinely unexamined cohort.

## H19 coverage reliability
- [x] H19a Rechecked H18 receipts and raw directory. 2026 archive absent. Prior blend passed loss comparison but had larger absolute group gap.
- [x] H19b Fix H19_PROTOCOL.md before evaluating calibration changes. Run python -m research.h19 with .deps, single OMP and OpenBLAS threads, Agg, output results/h19-v1. Reuse H18 and H17 receipts; score additional day-30 and day-40 schedules, then audit and document.

- H17e 2025 delta77 scored 679 pairs.

- H17e 2025 cosmos1375 scored 863 pairs.

- H17e 2025 dmsp11 scored 441 pairs.

- H17e 2025 cosmos886 scored 704 pairs.

- H17e 2025 meteor8 scored 134 pairs.

- H17e 2025 meteor17 scored 113 pairs.

- H17e 2025 delta72 scored 455 pairs.

- H17e 2025 sl14_87 scored 305 pairs.

- H17e 2025 sl14_91 scored 468 pairs.

- H18 schedule 30 saved, 2123 pairs.

- H18 schedule 40 saved, 2039 pairs.

- H19 schedule 30 calibration saved (2123 matched rows).

- H19 schedule 40 calibration saved (2039 matched rows).

- H19 schedule 50 calibration saved (2012 matched rows).

- H19 schedule 25 calibration saved (2230 matched rows).

- H19 schedule 35 calibration saved (2212 matched rows).

- H19 schedule 45 calibration saved (2175 matched rows).
- [x] H19b Replayed 4,162 new matches. Signed calibration widened absolute gap and increased loss beyond fixed. Fallback retained loss gain, but gap grew.
- [x] H19c Exploratory after H19b. Run python -m research.h19_guard on the same six schedules. Test a fixed 15% lower bound relative to the fixed control, two-sided bounds [0.85,1.15] and geometric pooling with 25% weight on fixed. Primary descriptive candidate uses two-sided bounds. Report all outcomes using the H19 metrics and scope. No search over limits or weights.
- [x] H19c Lower bound met the objectives on both pooled sets. Two-sided bounds met them on the additional schedules, with more low windows on earlier ones. H19d audit and freeze exploratory floor for 2026 using python -m research.h19_transfer rehearse. Then full suite and manuscript.
- [x] H19d Floor replayed exactly on 4,162 cached rows and frozen as an additional 2026 comparison. 58 tests passed. H19e documentation, manuscript, link and receipt audit.

- [x] H19e H19_RESULTS.md, README and manuscript section 25 updated. Verified 363 local links, executed 11 notebook cells, verified stored hashes and all embargo ledgers. No active commands.

## Current resume point after H19

Read H19_RESULTS.md and H19_PROTOCOL.md. H19 development complete. The chronology-based adjustments did not meet the objective. The exploratory floor max(blend, 0.85 times fixed) reduced gap and severe misses across pooled sets while preserving 3.1% and 6.3% lower loss than fixed. It gave up some of the blend's loss gain and did not improve calibration on every schedule. Preserve all comparisons.

Await verified 2026 history for the same 406 objects and confirm matching and input format. See H17_RESULTS.md. Under PYTHONPATH=.deps with single BLAS and OMP threads, run python -m research.h17_transfer run, then python -m research.h18_transfer run, then python -m research.h19_transfer run. The H19 companion is frozen in results/h19-v1/transfer/inputs.json. Audit each completion receipt and report fixed, blend and floor with gaps, loss, worst-window coverage, and sub-80% windows. Keep E06 and E10 dependencies from the H18 checkpoint.

## H20 | Unused launch groups
- [x] H20a Checked H19 handoff, prior launches, available archive counts and frozen H19 floor. No 2026 archive. Locked H20_PROTOCOL.md before screening smaller groups.
- H20b Run python -m research.h20 prepare with PYTHONPATH=.deps, single OMP/BLAS threads, Agg. Preserve results/h20-v1. Next score 2024, freeze model, score 2025, replay, evaluate both schedules and audit.

- H20b 2024 extraction verified.

- H20b 2025 extraction verified.

- H20b timing complete. Eligible groups ['titan68', 'titan65', 'cosmos397', 'delta75', 'sl14_78', 'cosmos249', 'cosmos252', 'ariane86'].
- [x] H20b Eight of 21 groups passed. H20c run python -m research.h20 2024 then python -m research.h20_report freeze. Resume same commands on interruption.

- H20 2024 titan68 scored 159 pairs.

- H20 2024 titan65 scored 248 pairs.

- H20 2024 cosmos397 scored 240 pairs.

- H20 2024 delta75 scored 232 pairs.

- H20 2024 sl14_78 scored 181 pairs.

- H20 2024 cosmos249 scored 189 pairs.

- H20 2024 cosmos252 scored 182 pairs.

- H20 2024 ariane86 scored 165 pairs.
- [x] H20c Calibration saved. H20d verify IDs and freeze model inputs.

- H20d Verified disjoint training IDs and sealed 2024 calibration. Next python -m research.h20 2025.
- [x] H20d Frozen. H20e python -m research.h20 2025 then python -m research.h20_report report.

- H20 2025 titan68 scored 325 pairs.

- H20 2025 titan65 scored 473 pairs.

- H20 2025 cosmos397 scored 463 pairs.

- H20 2025 delta75 scored 460 pairs.

- H20 2025 sl14_78 scored 330 pairs.

- H20 2025 cosmos249 scored 355 pairs.

- H20 2025 cosmos252 scored 329 pairs.

- H20 2025 ariane86 scored 284 pairs.
- [x] H20e Scores saved. H20f replay and H20g comparison underway.

- H20f Replayed 1596 discrepancies for 2024.

- H20f Replayed 3019 discrepancies for 2025.

- H18 schedule 20 saved, 1545 pairs.

- H20g Schedule 20 complete with 384 method-window rows.

- H18 schedule 40 saved, 1474 pairs.

- H20g Schedule 40 complete with 384 method-window rows.
- [x] H20f/g Raw replay verified 1,596 calibration and 3,019 test comparisons. Floor mean minimum 60.73%, solar-adjusted floor 62.84%, fixed 63.38%. Primary candidate passed against floor and fixed loss. Day 260 still critical.
- H20h Exploratory after inspecting results. Combine H17 peak factor with H20 solar correction, testing both 85% and 95% floors and the 95% solar-only control. No adjustment of coefficients. Cross-check the same rules on the six older H19 schedules. Run python -m research.h20_stress and retain all comparisons, including worst-window counts and dates outside day 260.
- [x] H20h Peak85 improved H20 minima but needs date sensitivity and held-out evaluation. Solar95 improved minima across both sets. H20i freeze companion via python -m research.h20_transfer rehearse then run tests. Future H20 transfer reads H19 transfer only after H17-H19 completion.
- H20i Rehearsal detected differing CSV group order. Align by launch, object and day before comparing predicted radii. Titan 1968 is high-altitude, include leave-out check.
- [x] H20i Rehearsal passed. H20j python -m pytest -q tests, manuscript and link audit.

- [x] H20j 58 tests passed with one Astropy cache warning. 376 documentation links checked, 11 notebook cells executed. Updated README, manuscript section 26, H20_RESULTS.md and coverage figure. No commands running.

## Current resume point after H20

Read H20_RESULTS.md. Retire all 21 H20 candidates from future unused-launch screens. Eight qualified under the 20-ID rule, three under 30. The 85% floor plus solar adjustment met the prespecified objectives against H19 floor minimum and fixed loss. The exploratory 95% floor plus solar adjustment exceeded fixed mean minimum and lowered loss on both pooled sets. Peak protection depended heavily on day 260. No later-year outcome is available.

Await approved 2026 data for the previously requested 406 IDs. See H17_RESULTS.md for input handling. Run python -m research.h17_transfer run then research.h18_transfer run, research.h19_transfer run and research.h20_transfer run as Python modules in that order, with .deps, single OMP/BLAS threads and Agg. Verify each inventory, score, missingness and completion receipt before advancing. H20 transfer is a supplemental test on the nine H16 groups. E06 and E10 dependencies in the H18 checkpoint remain open.

## H21 solar-adjusted 95% radius floor
- [x] H21a Verified prior prediction hashes and saved results/h21-v1/audit.csv via python -m research.h21_audit. Peak recovered 53 misses on day 260 and 22 elsewhere, increasing loss on four of five other triggers. 2026 archive still absent.
- [x] H21b Freeze a bounded alternative and new schedules before scoring.
- [x] H21c Score H20 then H16 with replay and per-start checkpoints.
- [x] H21d Compare outside peak period, full schedules and sensitivity.
- [x] H21e Rehearse transfer, test and document.
- [x] H21b Sealed H21_PROTOCOL.md and both cohorts with python -m research.h21 freeze. Run python -m research.h21 H20 then H16. H17e and H18 entries below are reused checkpoint writers under H21.

- H17e 2025 titan68 scored 647 pairs.

- H17e 2025 titan65 scored 947 pairs.

- H17e 2025 cosmos397 scored 934 pairs.

- H17e 2025 delta75 scored 897 pairs.

- H17e 2025 sl14_78 scored 678 pairs.

- H17e 2025 cosmos249 scored 722 pairs.

- H17e 2025 cosmos252 scored 650 pairs.

- H17e 2025 ariane86 scored 557 pairs.

- H18 schedule 22 saved, 1539 pairs.

- H18 schedule 32 saved, 1522 pairs.

- H18 schedule 42 saved, 1473 pairs.

- H18 schedule 48 saved, 1498 pairs.

- H21c H20 complete, replay {'year': 2025, 'pairs': 6032, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.

- H17e 2025 delta77 scored 1387 pairs.

- H17e 2025 cosmos1375 scored 1750 pairs.

- H17e 2025 dmsp11 scored 909 pairs.

- H17e 2025 cosmos886 scored 1407 pairs.

- H17e 2025 meteor8 scored 286 pairs.

- H17e 2025 meteor17 scored 290 pairs.

- H17e 2025 delta72 scored 950 pairs.

- H17e 2025 sl14_87 scored 614 pairs.

- H17e 2025 sl14_91 scored 950 pairs.

- H18 schedule 22 saved, 2240 pairs.

- H18 schedule 32 saved, 2133 pairs.

- H18 schedule 42 saved, 2085 pairs.

- H18 schedule 48 saved, 2085 pairs.

- H21c H16 complete, replay {'year': 2025, 'pairs': 8543, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.
- [x] H21c Replayed all 14,575 historical comparisons to within 2e-12 km. Next python -m research.h21_report.
- [x] H21d Primary passed both cohorts. Outside 240-280 minimum gains 1.50 and 0.62 points vs solar95, but higher loss vs solar95 and worse late loss vs fixed. Saved macro, windows, predictions, availability and omissions. Diagnose by date before any further development.
- [x] H21d.1 Sealed H21_FOLLOWUP.md after providing the required audit copy. Use python -m research.h21_gate with arguments H20, H16, report in sequence. Post hoc gate based on flux strength. Reused H17e/H18 and H21c log names below refer to results/h21-v1/gate (three schedules).

- H17e 2025 titan68 scored 482 pairs.

- H17e 2025 titan65 scored 709 pairs.

- H17e 2025 cosmos397 scored 684 pairs.

- H17e 2025 delta75 scored 661 pairs.

- H17e 2025 sl14_78 scored 518 pairs.

- H17e 2025 cosmos249 scored 528 pairs.

- H17e 2025 cosmos252 scored 491 pairs.

- H17e 2025 ariane86 scored 412 pairs.

- H18 schedule 27 saved, 1537 pairs.

- H18 schedule 37 saved, 1499 pairs.

- H18 schedule 47 saved, 1449 pairs.

- H21c H20 complete, replay {'year': 2025, 'pairs': 4485, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.

- H21 follow-up H20 starts 27, 37, 47 saved.

- H17e 2025 delta77 scored 1064 pairs.

- H17e 2025 cosmos1375 scored 1302 pairs.

- H17e 2025 dmsp11 scored 673 pairs.

- H17e 2025 cosmos886 scored 1030 pairs.

- H17e 2025 meteor8 scored 238 pairs.

- H17e 2025 meteor17 scored 220 pairs.

- H17e 2025 delta72 scored 703 pairs.

- H17e 2025 sl14_87 scored 463 pairs.

- H17e 2025 sl14_91 scored 706 pairs.

- H18 schedule 27 saved, 2199 pairs.

- H18 schedule 37 saved, 2144 pairs.

- H18 schedule 47 saved, 2056 pairs.

- H21c H16 complete, replay {'year': 2025, 'pairs': 6399, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.

- H21 follow-up H16 starts 27, 37, 47 saved.
- [x] H21d.2 Replayed 10,884 additional comparisons (three starts per cohort). Gate failed late loss against bounded for H16. Bounded beat solar95 minimum and fixed loss outside the peak on both. Investigate zero coverage. H21e initial tests 61 passed, one exact float equality differed by 3e-14. Changed cap test to absolute tolerance 1e-12.
- [x] H21e.1 62 tests passed, Astropy cache warning. Day 317 titan65 missed all 30. Removing start 37 reverses H16 follow-up loss advantage by 0.066 km. Check lagged weather and preserve diagnostics before rehearsal.
- [x] H21e.2 Saved post hoc stress and weather diagnostics via python -m research.h21_diagnostics. Lagged Ap + solar rise recovered 4/30 Titan 65 cases. Of six changed dates, only two improved loss. Keep exploratory.
- [x] H21e.3 Sealed python -m research.h21_transfer rehearse after 25,459 historical matches plus 8 weather checks. Actual 2026 TLEs still pending.
- [x] H21e.4 63 tests passed including lagged Ap and clock tests, one Astropy cache warning. Saved dates.png and dates.svg.
- [x] H21e.5 Updated H21_RESULTS.md, README and PAPER_DRAFT section 27. Verified 385 links and 11 review notebook code cells. H21 output receipts are local files.

## Current resume point after H21

Read H21_RESULTS.md and H17_RESULTS.md. Keep all historical results. The initial H21 experiment used four starts, the gate follow-up used three (ignore inherited four-schedule log wording in that follow-up). Bounded met both outside-period objectives but has unresolved individual failures. The absolute-flux gate failed its joint objective. The stress rule is exploratory. No confirmation from a later year yet.

- [ ] When approved 2026 TLEs arrive for the 406 H16 IDs, follow H17 input checks. Run python -m research.h17_transfer run then h18_transfer, h19_transfer, h20_transfer and h21_transfer with the same module prefix and run argument, one at a time. Check inventory, missingness and receipts before advancing. Use H21_RESULTS.md environment settings. Never overwrite a failed seal.
- [x] H22 historical audit, separate rules and supplemental late schedules completed below.
- [ ] Keep E06 and E10 dependencies in the H18 checkpoint open.

## H22 | Origin-time reliability
- [x] H22a Traced calendar_data.sample, rolling_sgp4.inputs and sgp4_states.features. Eligible age 0-3 days, 14-day B-star history and 30 +/-3 day propagation ending at origin. No future weather or target state in proposed adjustment. 2026 archive absent.
- [x] H22b Audit matched and missing rows across 56 dates, compare both failures.
- [x] H22c Freeze training, controls, shifted tests and future dates.
- [x] H22d Score and replay. Assess failures, ablations and loss tradeoffs.
- [x] H22e Verify, document and hand off.
- [x] H22b Verified 25,459 joins, matching ages and baseline errors. python -m research.h22_audit saved windows and availability. Day 317 median signed B-star revision +0.614 vs 0 elsewhere. Day 122 -0.013 with fresher observations. Median hindcast errors 99/137 km vs 134 km elsewhere. Next test different mechanisms.

- H22 history results\h22-v1\history/H20 verified 10517 prefix rows.

- H22 history results\h22-v1\history/H16 verified 14942 prefix rows.
- [x] H22b.2 python -m research.h22_history replayed available 30-day historical errors and added seven-day errors, 28-day revisions and B-star perturbation estimates using only prior elements. Titan 65 day 317 median 7-day mismatch +0.474, day 122 -0.108. 28-day comparison also quiet on 122.

- H22c Sealed protocol, model and shifted schedules. Next python -m research.h22 train.

- H22c 2024 titan68 saved 1122 labels.

- H22c 2024 titan65 saved 1834 labels.

- H22c 2024 cosmos397 saved 1748 labels.

- H22c 2024 delta75 saved 1702 labels.

- H22c 2024 sl14_78 saved 1314 labels.

- H22c 2024 cosmos249 saved 1433 labels.

- H22c 2024 cosmos252 saved 1324 labels.

- H22c 2024 ariane86 saved 1209 labels.

- H22c 2024 delta77 saved 2794 labels.

- H22c 2024 cosmos1375 saved 3241 labels.

- H22c 2024 dmsp11 saved 1887 labels.

- H22c 2024 cosmos886 saved 2768 labels.

- H22c 2024 meteor8 saved 607 labels.

- H22c 2024 meteor17 saved 642 labels.

- H22c 2024 delta72 saved 1814 labels.

- H22c 2024 sl14_87 saved 1222 labels.

- H22c 2024 sl14_91 saved 1789 labels.

- H22c Trained 5 models. {'n': 28450, 'latest': 1734805939.235904, 'days': [35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150, 155, 160, 165, 170, 175, 180, 185, 190, 195, 200, 205, 210, 215, 220, 225, 230, 235, 240, 245, 250, 255, 260, 265, 270, 275, 280, 285, 290, 295, 300, 305, 310, 315, 320, 325]}
- [x] H22c 28,450 matched 2024 training rows for 17 groups. H17e, H18, H21c entries below belong to H22 shifted replay. Resume python -m research.h22 H20 then H16 if interrupted. Run python -m research.h22_report development and shifted.

- H17e 2025 titan68 scored 620 pairs.

- H17e 2025 titan65 scored 949 pairs.

- H17e 2025 cosmos397 scored 919 pairs.

- H17e 2025 delta75 scored 903 pairs.

- H17e 2025 sl14_78 scored 684 pairs.

- H17e 2025 cosmos249 scored 711 pairs.

- H17e 2025 cosmos252 scored 647 pairs.

- H17e 2025 ariane86 scored 548 pairs.

- H18 schedule 24 saved, 1522 pairs.

- H18 schedule 34 saved, 1516 pairs.

- H18 schedule 44 saved, 1519 pairs.

- H18 schedule 49 saved, 1424 pairs.

- H21c H20 complete, replay {'year': 2025, 'pairs': 5981, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.

- H22 history results\h22-v1\shifted\history/H20 verified 5981 prefix rows.

- H22d H20 shifted forecasts, replay and history saved.

- H22d development 25459 comparisons and ablations sealed.

- H17e 2025 delta77 scored 1396 pairs.

- H17e 2025 cosmos1375 scored 1716 pairs.

- H17e 2025 dmsp11 scored 918 pairs.

- H17e 2025 cosmos886 scored 1399 pairs.

- H17e 2025 meteor8 scored 301 pairs.

- H17e 2025 meteor17 scored 272 pairs.

- H17e 2025 delta72 scored 930 pairs.

- H17e 2025 sl14_87 scored 623 pairs.

- H17e 2025 sl14_91 scored 926 pairs.

- H18 schedule 24 saved, 2221 pairs.

- H18 schedule 34 saved, 2181 pairs.

- H18 schedule 44 saved, 2112 pairs.

- H18 schedule 49 saved, 1967 pairs.

- H21c H16 complete, replay {'year': 2025, 'pairs': 8481, 'max_error_difference_km': 1.8189894035458565e-12}. All four schedules cached.

- H22 history results\h22-v1\shifted\history/H16 verified 8481 prefix rows.

- H22d H16 shifted forecasts, replay and history saved.
- [x] H22d.1 Replayed 14,462 shifted pairs. Development guard recovered both failures partially. Standalone tree lower loss, base guard surprisingly competitive. Before reading shifted outcomes add separate post hoc comparison of direct ablations, dense vs sparse training and direct + shock.

- H22d.2 Direct controls frozen before reading shifted metrics.

- H22d shifted 14462 comparisons and ablations sealed.

- H22d development 25459 comparisons and ablations sealed.

- H22 standalone controls saved for development.

- H22d shifted 14462 comparisons and ablations sealed.

- H22 standalone controls saved for shifted.
- [x] H22d.3 Shifted primary guard passed both criteria even deleting any single start or launch. H16 minimum 70.94 to 80.03%, H20 66.77 to 78.50%. Coverage about 94.5%, wider than target. Standalone learner loss 100.20 and 93.23 km.
- [x] H22d.4 Direct controls saved. Dense 28,450 vs sparse 3,861 labels. Removing revisions or history worsened direct loss on both pools, removing age mixed. Reinforced day 317 coverage 90.32%, Titan 65 24/30. Simpler direct base achieved stronger minima but wider radii.

- H22e Reproduced 4229 weather-free historical rows on starts 37 and 42.
- [x] H22e.1 Supplemental rehearsal reproduced 4,229 matches on starts 37 and 42. 2026 weather ends October 31. This direct-only supplemental path uses no weather. Found a potential timestamp type mismatch in the pending primary transfer, add an end-to-end primary rehearsal before handoff.

- H22e Primary transfer replayed 2221 joins and forecasts.

- H22e Reproduced 4229 weather-free historical rows on starts 37 and 42.
- [x] H22e.2 transfer-v2/inputs.json is authoritative. Original supplemental-only rehearsal source archived under transfer/. Fixed timestamp representation, verified 2,221 primary and 4,229 supplemental predictions.
- [x] H22e.3 67 tests passed including future-epoch isolation, missing history, age, guard bounds and ablation inputs. One Astropy cache warning. Next cross-check 2024 training labels and build paper table.
- [x] H22e.4 python -m research.h22_summary reproduced 3,861 training labels within 2e-12 km, checked identical direct and primary standalone predictions, saved comparison and failure tables plus PNG/SVG.
- [x] H22e.5 Updated H22_RESULTS.md, README.md and PAPER_DRAFT.md section 28. Verified 398 local links and executed all 11 review notebook code cells.

## Current resume point after H22

Read H22_RESULTS.md and H17_RESULTS.md. Preserve H22 evidence and transfer-v2 inputs. Guard lowered loss and improved minima in both shifted cohorts but overcovered late dates. Dense standalone models reduced loss further. The simple control achieved stronger minima with wider radii. Day 122 cause unresolved. Never interpret shifted dates as independent years.

- [ ] Once the approved annual 2026 archive arrives for the H16 cohort, follow H17 input checks then run python -m research.h17_transfer run, followed by h18_transfer, h19_transfer, h20_transfer, h21_transfer, h22_transfer in that order with the same research prefix and run argument. Check receipts and missingness after each. Then python -m research.h22_transfer supplement for offsets 122 and 317. Check label completeness through offset 353. No additional weather file needed. See H22_RESULTS.md for environment and resume commands.
- [x] H23 tested training density and launch familiarity, date-balanced sampling, past-only scaling and uncertainty reduction. H22 preserved.
- [ ] E06 and E10 dependencies from H18 remain open.

## H23 | Transfer to unfamiliar launch groups
- [x] H23a Read H22/H17 handoff. 2026 annual archive absent. Located 2025 elements for H12Ã¢â‚¬â€œH15. These groups appeared in prior research but can test H22 standalone trees trained only on H16/H20. H21 is not a clean comparator for these groups.
- [x] H23b Verify launch and object separation and freeze folds.
- [x] H23c Freeze past-only calibration, controls and evaluation. Run folds with checkpoints.
- [x] H23d Score additional launch groups and check failure dates, coverage, size and loss.
- [x] H23e Verify, document and record next steps.

- H23b Sealed 45 disjoint launches, 8133 unique member IDs. 28 external groups.

- H23c Protocol, sources, model and policies sealed. Run python -m research.h23 folds then external.

- H23c 0 fit on 22786 pairs. Past width factor 0.8974.

- H23c 1 fit on 20735 pairs. Past width factor 0.9339.

- H23c 2 fit on 24886 pairs. Past width factor 0.9336.

- H23c 3 fit on 23312 pairs. Past width factor 0.9163.

- H23c 4 fit on 22081 pairs. Past width factor 0.8972.

- H23 H20/titan68 cached 937 pairs.

- H23 H20/titan65 cached 1415 pairs.

- H23 H20/cosmos397 cached 1379 pairs.

- H23 H20/delta75 cached 1348 pairs.

- H23 H20/sl14_78 cached 1021 pairs.

- H23 H20/cosmos249 cached 1064 pairs.

- H23 H20/cosmos252 cached 969 pairs.

- H23 H20/ariane86 cached 820 pairs.

- H23 H16/delta77 cached 2091 pairs.

- H23 H16/cosmos1375 cached 2583 pairs.

- H23 H16/dmsp11 cached 1356 pairs.

- H23 H16/cosmos886 cached 2098 pairs.

- H23 H16/meteor8 cached 436 pairs.

- H23 H16/meteor17 cached 416 pairs.

- H23 H16/delta72 cached 1405 pairs.

- H23 H16/sl14_87 cached 925 pairs.

- H23 H16/sl14_91 cached 1400 pairs.

- H23 0 predictions and checksums complete.

- H23 1 predictions and checksums complete.

- H23 2 predictions and checksums complete.

- H23 3 predictions and checksums complete.

- H23 4 predictions and checksums complete.

- H23 folds report sealed. 21663 matches, 0 empty windows.

- H23c external fit on 28450 pairs. Past width factor 0.9184.

- H23 H12/sl14 cached 3536 pairs.

- H23 H12/centaur cached 1945 pairs.

- H23 H12/amc14 cached 1257 pairs.
- [x] H23c Five folds and 21,663 held matches complete. Pooled guard mean minimum 78.71% vs 77.23%, loss 98.18 vs 100.75 but only 0.03% smaller radius. Uniform reduction cost 2.27 points. External scoring in progress. Next diagnose size by predicted radius on folds only.

- H23 H13/agena cached 9983 pairs.

- H23 H13/delta cached 7874 pairs.

- H23 H13/sl16 cached 5809 pairs.

- H23d.1 Sealed secondary taper before reading external results.

- H23 H13/ablestar cached 7691 pairs.

- H23 H13/centaur14 cached 974 pairs.

- H23 H13/ariane cached 970 pairs.

- H23 H13/pegasus cached 1751 pairs.

- H23d.2 folds taper and flat comparison sealed.

- H23 H14/ops cached 3878 pairs.

- H23 H14/delta73 cached 7377 pairs.

- H23 H14/thorad cached 5112 pairs.

- H23 H14/cz4 cached 4997 pairs.

- H23 H14/sl8 cached 3738 pairs.

- H23 H14/cosmos970 cached 3038 pairs.

- H23 H14/titan cached 793 pairs.
- [x] H23d.3 Taper on folds reduced mean radius 3.33% and loss 4.27 km, mean minimum fell 0.13 percentage points, sub-80 windows rose from 57 to 63. Evaluate half of this taper as a coverage-first compromise, preserve original tests. External feature extraction ongoing.

- H23 H14/sl16b cached 1524 pairs.

- H23 H15/delta76 cached 6190 pairs.

- H23 H15/delta78 cached 5341 pairs.

- H23 H15/cosmos1823 cached 1874 pairs.

- H23 H15/cz4_90 cached 2853 pairs.

- H23 H15/nimbus cached 2218 pairs.

- H23 H15/cosmos2499 cached 622 pairs.

- H23 H15/pslv cached 1159 pairs.

- H23 H15/agena69 cached 2543 pairs.

- H23 H15/cosmos839 cached 2372 pairs.

- H23 H15/cz3c cached 722 pairs.

- H23 external predictions and checksums complete.

- H23d.4 Locked 50% taper sensitivity before reading external scores.

- H23 external report sealed. 98141 matches, 0 empty windows.

- H23d.5 folds halfway sensitivity saved.

- H23d.2 external taper and flat comparison sealed.

- H23d.5 external halfway sensitivity saved.

- H23 verification H20 replayed 8953 pairs.

- H23 verification H16 replayed 12710 pairs.

- H23 verification H12 replayed 6738 pairs.

- H23 verification H13 replayed 35052 pairs.

- H23 verification H14 replayed 30457 pairs.

- H23 verification H15 replayed 25894 pairs.
- [x] H23d.6 External 98,141 total matches. Primary pool minimum 76.34 vs 75.30%, radius 918 vs 938 km, but coverage 89.62% and loss worse by 0.85 km. Failed joint target. Investigate poor transfer using orbital regimes and historical error scales, keep exploratory results separate.
- [x] H23d.7 Independently replayed all 119,804 forecast errors within 4e-12 km. Half taper reduced external coverage to 89.26%. High eccentricity (e>0.1) accounted for only 24/3861 sparse source cases vs 1417/17865 additional. Next exploratory broader training with whole-cohort exclusions.

- H23d.8 Sealed exploratory augmentation before broad model fitting.

- H23 broad H12 historical features complete.

- H23 broad H13 historical features complete.

- H23 broad H14 historical features complete.

- H23 broad H15 historical features complete.

- H23 broad fit excluding 0, 40651 rows.

- H23 broad fit excluding 1, 38600 rows.

- H23 broad fit excluding 2, 42751 rows.

- H23 broad fit excluding 3, 41177 rows.

- H23 broad fit excluding 4, 39946 rows.

- H23 broad folds report sealed.
- [x] H23e.1 All 71 tests passed, one Astropy cache warning. Fold and external reports preserved. Broader training using 17,865 additional 2024 labels in progress. Plan held-launch 2026 companion for H16 IDs after H22.

- H23 broad fit excluding H12, 45003 rows.

- H23 broad fit excluding H13, 39850 rows.

- H23 broad fit excluding H14, 40941 rows.

- H23 broad fit excluding H15, 41601 rows.

- H23 broad external report sealed.
- [x] H23d.9 Broader models complete. Equal log blend met four aggregate goals in folds and rotated external, reductions in mean minima 1.20 and 0.28 points. External mean size saving only 0.24%, sensitive to omissions. Support variant improved minima but cost 6% more radius externally. No blanket improvement.

- H23e.2 Extra date comparison frozen. No subsequent tuning.

- H23 extra starts saved for titan68.

- H23 extra starts saved for titan65.

- H23 extra starts saved for cosmos397.

- H23 extra starts saved for delta75.

- H23 extra starts saved for sl14_78.

- H23 extra starts saved for cosmos249.

- H23 extra starts saved for cosmos252.

- H23 extra starts saved for ariane86.

- H23 extra starts saved for delta77.

- H23 extra starts saved for cosmos1375.

- H23 extra starts saved for dmsp11.

- H23 extra starts saved for cosmos886.

- H23 extra starts saved for meteor8.

- H23 extra starts saved for meteor17.

- H23 extra starts saved for delta72.

- H23 extra starts saved for sl14_87.

- H23 extra starts saved for sl14_91.

- H23 folds extra schedules scored.

- H23 extra starts saved for sl14.

- H23 extra starts saved for centaur.

- H23 extra starts saved for amc14.

- H23 extra starts saved for agena.

- H23 extra starts saved for delta.

- H23 extra starts saved for sl16.

- H23 extra starts saved for ablestar.

- H23 extra starts saved for centaur14.

- H23 extra starts saved for ariane.

- H23 extra starts saved for pegasus.

- H23 extra starts saved for ops.

- H23 transfer matched 4229 H16 historical rows.

- H23 extra starts saved for delta73.

- H23 extra starts saved for thorad.

- H23 extra starts saved for cz4.

- H23 extra starts saved for sl8.

- H23 extra starts saved for cosmos970.

- H23 extra starts saved for titan.

- H23 extra starts saved for sl16b.

- H23 extra starts saved for delta76.

- H23 extra starts saved for delta78.

- H23 extra starts saved for cosmos1823.

- H23 extra starts saved for cz4_90.

- H23 extra starts saved for nimbus.

- H23 extra starts saved for cosmos2499.

- H23 extra starts saved for pslv.

- H23 extra starts saved for agena69.

- H23 extra starts saved for cosmos839.

- H23 extra starts saved for cz3c.

- H23 external extra schedules scored.

- H23e Summary tables and figures complete. Historical receipts verified.
- [x] H23e.3 Extra dates yielded 40,378 pairs. No method met strict criteria everywhere. Meteor 8 offset 238 missed all five. Compromise lowered primary loss for 14/17 and 26/28 launches. H23 transfer rehearsed 4,229 H16 predictions.

- H23e Extra replay 40378 pairs, max difference 1.8189894035458565e-12 km. Small-window checks saved.
- [x] H23e.4 Independent SGP4 replay verified all 40,378 extra pairs within 2e-12 km. Size sensitivity saved. 72 tests passed, one Astropy cache warning.
- [x] H23e.5 Updated README, H23_RESULTS.md and manuscript section 29. Verified 411 local links and 11 notebook cells. Historical results remain under results/h23-v1.

## Current resume point after H23

Read H23_RESULTS.md and H22_RESULTS.md. No rule met the strict smaller-radius and coverage objectives on both panels and both schedule sets. Preserve the full, pooled, broader average, support and compromise predictions. H23 historical checks complete, including the frozen 4,229-row transfer rehearsal. The supplemental 28 launches were held out of their own fits but previously used in research. Do not present this as independent later-year evidence.

- [ ] When 2026 data arrives follow H17_RESULTS.md and H22_RESULTS.md. Run python -m research.h17_transfer run through h22_transfer run in order, verify each receipt and missingness, then python -m research.h22_transfer supplement followed by python -m research.h23_transfer run. Inspect availability and all methods. The 406-ID request supports the H16 later-year test only. Keep E06 and E10 dependencies from H18 open.
- [x] H24 audited Meteor 8, tested eccentric transfer and completed source-year calibration and paired resampling. H23 preserved.

## H24 | Failure analysis, eccentric orbits and paired uncertainty
- [x] H24a Read handoff and H22/H23 reports. The 2026 archive is still absent. H23 remains fixed. Its source split and 2024Ã¢â‚¬â€œ25 element histories are available.
- [x] H24b Reconstruct Meteor 8 offset 238, including missing cases and signed error components. Audit eccentric training support.
- [x] H24c Lock models, past-only validation and paired resampling before evaluating candidates.
- [x] H24d Score held groups, ablations and date sensitivity. Preserve original H23 comparisons.
- [x] H24e Compute paired launch and time-block intervals and influence checks.
- [x] H24f Test, document findings and hand off.

- H24b Meteor replayed and support audited. {'absent': 12, 'stale': 15, 'missing': 18, 'matched': 5, 'short': 2}
- [x] H24b Verified all five signed residuals, 47 unavailable cases and H23 geometry support. Median day-238 error 922 km, all five predominantly positive along track. Only two had seven-day hindcasts. Both Centaur groups have zero B-star. Next save broader RTN and weather diagnostics.

- H24b.2 Retrospective flux, signed directions and B-star sensitivity saved separately.

- H24c Frozen protocol and feature/model sources. Run h24_data 2024, h24_model train, h24_data 2025.

- H24d 2024 centaur prefix features saved, 3059 matches.

- H24d 2024 amc14 prefix features saved, 1977 matches.

- H24d 2024 centaur14 prefix features saved, 1515 matches.

- H24d 2024 ariane prefix features saved, 1451 matches.

- H24d 2024 titan prefix features saved, 1082 matches.

- H24d 2024 cz3c prefix features saved, 1314 matches.

- H24d H12 excluded, 5362 source rows, 2024-only factor 1.1218.

- H24d H13 excluded, 7432 source rows, 2024-only factor 1.2541.

- H24d H14 excluded, 9316 source rows, 2024-only factor 1.2684.

- H24d H15 excluded, 9084 source rows, 2024-only factor 1.3223.
- [x] H24c 10,398 source matches. Four outer cohort exclusions completed, calibration multipliers 1.122 to 1.322. Run python -m research.h24_report after all 2025 features. Original prediction files untouched.

- H24d 2025 centaur prefix features saved, 2631 matches.

- H24d 2025 amc14 prefix features saved, 1665 matches.

- H24d 2025 centaur14 prefix features saved, 1295 matches.

- H24d 2025 ariane prefix features saved, 1296 matches.

- H24d 2025 titan prefix features saved, 1055 matches.

- H24d 2025 cz3c prefix features saved, 967 matches.

- H24d amc14 verified 1665 matched rows and H23 average.

- H24d centaur verified 2631 matched rows and H23 average.

- H24d ariane verified 1296 matched rows and H23 average.

- H24d centaur14 verified 1295 matched rows and H23 average.

- H24d titan verified 1055 matched rows and H23 average.

- H24d cz3c verified 967 matched rows and H23 average.

- H24d Scores, ablations and omissions sealed.

- H24e eccentric paired resampling complete, 10 contrasts.

- H24e folds paired resampling complete, 3 contrasts.

- H24e external paired resampling complete, 3 contrasts.
- [x] H24d/e Scored 8,909 matched eccentric pairs (4,379 primary). Calibrated model reduced primary loss in all six launches, but radius rose 18.3%. Crossed cluster coverage interval includes zero. Worst 1/4 Centaur14 day 244. Preserve all results.

- H24f.1 Locked 2022 to 2023 backtest for 696 listed members.

- H24f 2022 verified 100542 archived elements.

- H24f 2022 amc14 archived 2255 rows.

- H24f 2025 paired calibration H12 saved.

- H24f 2022 centaur archived 3874 rows.

- H24f 2025 paired calibration H13 saved.

- H24f 2022 ariane archived 1997 rows.

- H24f 2025 paired calibration H14 saved.

- H24f 2022 centaur14 archived 1947 rows.

- H24f 2025 paired calibration H15 saved.

- H24f 2025 historical replication and resampling complete.

- H24f 2022 titan archived 1489 rows.

- H24f 2022 cz3c archived 1393 rows.
- [x] H24f.2 All 2022 source caches complete. 2025 replication and 77 tests passed with one Astropy cache warning. 2023 extraction interrupted because H12 expects one ZIP member. Resume at extraction with verified archive selection, preserving sources.json and 2022 outputs.

- H24f 2023 verified 86917 archived elements.

- H24f 2023 amc14 archived 976 rows.

- H24f 2023 centaur archived 1900 rows.

- H24f 2023 ariane archived 918 rows.

- H24f 2023 centaur14 archived 908 rows.

- H24f 2023 titan archived 570 rows.

- H24f 2023 cz3c archived 625 rows.

- H24f 2023 paired calibration H12 saved.

- H24f 2023 paired calibration H13 saved.

- H24f 2023 paired calibration H14 saved.

- H24f 2023 paired calibration H15 saved.

- H24f 2023 historical replication and resampling complete.

- H24f 2026 companion replayed 4379 2025 predictions. 696-ID list saved.
- [x] H24f.3 h24_zip accepted only tle2023.txt plus its AppleDouble companion. 5,897 earlier test pairs scored. Equal-calibration loss changes -48.56 km in 2023 and -21.27 in 2025. Coverage gain intervals overlap zero. Keep years separate.

- H24f Paired figure, 28-group conditional policy and final evidence receipts verified.
- [x] H24f.4 Conditional 28-group result preserved separately. Transfer rehearsal reproduced 4,379 forecasts. The 696-ID eccentric panel needs a full archive or separate coverage beyond the prior 406 IDs.
- [x] H24f.5 Updated README, manuscript sections 30Ã¢â‚¬â€œ31 and H24_RESULTS.md. 79 tests passed with one Astropy cache warning. Verified 433 local links and executed 11 review notebook cells. All H24 outputs are under results/h24-v1.

## Current resume point after H24

Read H24_RESULTS.md, H24_PROTOCOL.md and H24_BACKTEST.md. Preserve existing fits and evidence. Six-launch loss reductions were more consistent than coverage gains. Mean radius rose 18.3% vs H23 broad. Meteor 8 day 238 is nearly circular and remains unresolved. H12 coverage is below 90%. Use research.h24_zip for the 2023 archive, which contains AppleDouble metadata.

- [ ] When data arrives, follow the earlier H17 to H23 transfer sequence with input and receipt checks. H24 separately needs the six eccentric launches (results/h24-v1/transfer/norad-ids.txt, 696 listed IDs). A full annual archive covers both panels. A 406-ID subset does not. Retain subset exports separately. Verify raw coverage through offset 360 before interpreting late outcomes. Run python -m research.h24_transfer run for H24 only when its inputs are present. 2026 results have not been measured.
- [x] H25 historical radius budgets, cohort exclusions and missing-label sensitivity completed below. E06 and E10 dependencies from H18 remain open.

## H25 | Radius efficiency and failure audit
- [x] H25a Reviewed H24 handoff, protocols and artifacts. 2026 archive absent. Preserve H24 fits and use source-year selection and cohort exclusions.
- [x] H25b Diagnose Centaur 14 and AMC 14 errors, timing, missing targets and window size.
- [x] H25c Freeze budget, methods and evaluation rules. Main fits used 2022 and 2024 only. Separate bridge used 2023 to predict 2024.
- [x] H25d Compare held-out forecasts against calibrated and blended controls, including missing-label sensitivity.
- [x] H25e Paired statistics, verification, documentation and resume point.

- H25b 2025 matched identities, timing and focus-group residuals verified.

- H25b 2023 matched identities, timing and focus-group residuals verified.
- [x] H25b Day 244 Centaur 14 had 1/4 covered with 10 missing eligible targets. AMC 14 day 194 had 18/28 and 12 missing. Actual endpoint speeds differed from nominal 30-day speeds. Use earlier TLE speeds only. Saved geometry, timing bounds and object-level errors.

- H25c.1 Protocol, splits and prefix feature code frozen. Prepare 2024, 2022, 2025, 2023 in order.

- H25c 2024 amc14 1977 speed histories cached.

- H25c 2024 centaur 3059 speed histories cached.

- H25c 2024 ariane 1451 speed histories cached.

- H25c 2024 centaur14 1515 speed histories cached.

- H25c 2024 titan 1082 speed histories cached.

- H25c 2024 cz3c 1314 speed histories cached.

- H25c 2022 amc14 2255 speed histories cached.

- H25c 2022 centaur 3874 speed histories cached.

- H25c 2022 ariane 1997 speed histories cached.

- H25c 2022 centaur14 1947 speed histories cached.

- H25c 2022 titan 1489 speed histories cached.

- H25c 2022 cz3c 1393 speed histories cached.

- H25c 2025 amc14 1665 speed histories cached.

- H25c 2025 centaur 2631 speed histories cached.

- H25c.2 Frozen model and historical budget implementation. Run h25_model 2024 then 2022.

- H25c 2025 ariane 1296 speed histories cached.

- H25c 2025 centaur14 1295 speed histories cached.

- H25c 2025 titan 1055 speed histories cached.

- H25c 2025 cz3c 967 speed histories cached.

- H25c 2023 amc14 976 speed histories cached.

- H25c 2023 centaur 1900 speed histories cached.

- H25c 2023 ariane 918 speed histories cached.

- H25c 2024 excluded H12. Source mean budget 1633.49 km, H24 scale reproduced.

- H25c 2023 centaur14 908 speed histories cached.

- H25c 2023 titan 570 speed histories cached.

- H25c 2023 cz3c 625 speed histories cached.

- H25c 2024 excluded H13. Source mean budget 2679.24 km, H24 scale reproduced.

- H25c 2024 excluded H14. Source mean budget 1933.46 km, H24 scale reproduced.

- H25c 2024 excluded H15. Source mean budget 1824.73 km, H24 scale reproduced.

- H25c 2022 excluded H12. Source mean budget 1058.45 km, H24 scale reproduced.

- H25d 2025 replayed H24 on 8909 rows. Paired comparisons saved.

- H25c 2022 excluded H13. Source mean budget 1841.94 km, H24 scale reproduced.

- H25c 2022 excluded H14. Source mean budget 1321.38 km, H24 scale reproduced.
- [x] H25d.1 Primary joint on 2025 lowered mean radius 3.1%, but missed joint goal. Phase-only cut radius 7.46%, modestly lower loss, mean minimum down 0.22 points. Joint protected AMC 14 while phase helped Centaur 14. Freeze a separate exploratory pooling sensitivity before reading 2023 outcomes.

- H25c 2022 excluded H15. Source mean budget 1162.85 km, H24 scale reproduced.

- H25d.2 Exploratory combination frozen before 2023 scoring.

- H25d 2023 replayed H24 on 5897 rows. Paired comparisons saved.

- H25d.3 2025 pooling and budget sensitivity saved.

- H25d.3 2023 pooling and budget sensitivity saved.
- [x] H25d.4 Standard comparisons and cluster resampling complete. H25 joint reduced 2023 loss but coverage fell to 85.49%. Repaired a missing sensitivity-module import before running the separate two-day check.

- H25d 2025 Ã‚Â±2-day sensitivity added 438 pairs, all earlier radii reproduced.

- H25d 2023 Ã‚Â±2-day sensitivity added 406 pairs, all earlier radii reproduced.
- [x] H25d.5 Ã‚Â±2-day sensitivity complete, 438 extra cases in 2025 and 406 in 2023. Original radii reproduced. Unconstrained pool met four aggregate goals only in 2025. Next 2023 to 2024 sensitivity with rules unchanged. Keep years separate due to source overlap.

- H25 bridge locked for chronological 2023Ã¢â‚¬â€œ24 check, no changes to pooling rules.

- H25 bridge 2023 amc14 1778 pairs generated and replayed.

- H25 bridge 2023 centaur 3396 pairs generated and replayed.

- H25 bridge 2023 ariane 1678 pairs generated and replayed.

- H25 bridge 2023 centaur14 1626 pairs generated and replayed.

- H25 bridge 2023 titan 1063 pairs generated and replayed.

- H25 bridge 2023 cz3c 1181 pairs generated and replayed.

- H25 bridge 2024 amc14 1072 pairs generated and replayed.

- H25 bridge 2024 centaur 1773 pairs generated and replayed.

- H25 bridge 2024 ariane 797 pairs generated and replayed.

- H25 bridge 2024 centaur14 845 pairs generated and replayed.

- H25e Reproduced 4379 2025 rows, all variants. 2026 companion sealed.

- H25 bridge 2024 titan 588 pairs generated and replayed.

- H25 bridge 2024 cz3c 699 pairs generated and replayed.

- H25 bridge H12 calibration and held predictions saved.

- H25 bridge H13 calibration and held predictions saved.
- [x] H25e.1 83 tests passed including target independence, temporal and cohort assertions, source budgets, matching and pooling. Astropy cache warning persists. H25 2026 companion reproduced 4,379 historical rows for all variants.

- H25 bridge H14 calibration and held predictions saved.

- H25 bridge H15 calibration and held predictions saved.

- H25 bridge 2024 sensitivity sealed, models unchanged.
- [x] H25e.2 2024 bridge replay complete, 5,774 held matches. Pool reduced loss and mean radius in each historical year, but 2024 minimum marginally declined and 2023 coverage fell. No universal replacement. Preserve separate results.

- H25e Verified 52 source budgets, all paired point estimates and report receipts. Chart saved.
- [x] H25e.3 Verified 52 source-budget calculations, paired estimates, 83 tests, 450 local links and 11 notebook cells. Updated README, H25_RESULTS.md and PAPER_DRAFT.md section 31. Results and receipts under results/h25-v1.

## Current resume point after H25

Read H25_RESULTS.md, H25_PROTOCOL.md and H25_FOLLOWUP.md. Preserve H24 as the reference. The exploratory pool met all objectives in 2025 but did not preserve all coverage measures in 2023 and 2024. Keep the failed prespecified combination and the missing-label sensitivity in the paper. Historical analyses are not prospective confirmation.

- [ ] When the 2026 annual archive is available, follow H17 through H24 in order, including the H22 supplement, then python -m research.h25_transfer run. Verify H24 completeness through offset 360 and H25 receipts. Same 696 H24 IDs, separate from 406 H16 IDs. H25 has no additional data requirement. Do not replace an annual archive with a subset export.
- [ ] While waiting, H26 can evaluate phase and sampling bias using a fixed 30-day endpoint constructed from bracketing catalogue references. Quantify disagreement between the two propagated references and audit missingness by orbit phase. Keep this diagnostic separate from the original matched endpoint scores, avoid treating interpolation as truth, and freeze comparisons before reading outcomes. Retain E06 and E10 dependencies from H18.

## H26 | Exact-horizon reference and phase audit
- [x] H26a Read handoff, H25 results, protocols and source contracts. 2026 archive still absent. Keep existing forecasts and all H23Ã¢â‚¬â€œH25 artifacts unchanged.
- [x] H26b Seal comparisons, clock, phase bins and source hashes before outcome analysis.
- [x] H26c Replay original comparisons and save bracketing references for all three historical years by launch.
- [x] H26d Quantify selection, phase, disagreement, coverage, loss, sensitivity and paired uncertainty.
- [x] H26e Test edge cases, verify artifacts, prepare later-year companion and update paper and handoff.

- H26b Protocol, clocks, phase bins, sources and prior outputs frozen. Run h26 2023, 2024, 2025.

- H26c 2023 amc14 replayed 976 H25 labels and cached brackets.

- H26c 2023 centaur replayed 1900 H25 labels and cached brackets.

- H26c 2023 ariane replayed 918 H25 labels and cached brackets.

- H26c 2023 centaur14 replayed 908 H25 labels and cached brackets.

- H26c 2023 titan replayed 570 H25 labels and cached brackets.

- H26c 2023 cz3c replayed 625 H25 labels and cached brackets.

- H26c 2023 panel and availability receipts complete.

- H26c 2024 amc14 replayed 1072 H25 labels and cached brackets.

- H26c 2024 centaur replayed 1773 H25 labels and cached brackets.

- H26c 2024 ariane replayed 797 H25 labels and cached brackets.

- H26c 2024 centaur14 replayed 845 H25 labels and cached brackets.

- H26c 2024 titan replayed 588 H25 labels and cached brackets.

- H26c 2024 cz3c replayed 699 H25 labels and cached brackets.

- H26c 2024 panel and availability receipts complete.

- H26c 2025 amc14 replayed 836 H25 labels and cached brackets.

- H26c 2025 centaur replayed 1251 H25 labels and cached brackets.

- H26c 2025 ariane replayed 656 H25 labels and cached brackets.

- H26c 2025 centaur14 replayed 639 H25 labels and cached brackets.

- H26c 2025 titan replayed 513 H25 labels and cached brackets.

- H26c 2025 cz3c replayed 484 H25 labels and cached brackets.

- H26c 2025 panel and availability receipts complete.

## Local closeout and simulator transition
No commits or pushes unless requested. H26d1 verify sealed panels and score all clocks. H26d2 paired intervals and interpretation. H26e tests, future entry point and report. Then S01 own-model error analysis, S02 synthetic breakup and orbit simulator, S03 validation and next fitting plan. Stop expanding the calibration branch.

H26d1 2023 receipt checks and original metric replay passed. Saved phase, comparison, agreement and window tables. Next add intervals and run all three years.

- H26d 2023 verified panels, phase, clocks, sensitivities and paired intervals.

- H26d 2024 verified panels, phase, clocks, sensitivities and paired intervals.

- H26d 2025 verified panels, phase, clocks, sensitivities and paired intervals.

H26d2 Complete. All original metrics replayed within 1e-9. Retained 2746, 2685 and 1809 common rows. The three H24 40-day crossed clock-loss ranges include zero. No new calibration proposed.

H26e Historical branch closed. H26_RESULTS.md and manuscript updated. Two edge tests, 466 links and 11 notebook cells passed before report addition. Guarded 2026 entry point prepared, no future data scored. S01 next.

S01 research.own_orbit saved results/simulator-v1/orbit.csv. Joint better on every seed for 107/135, worse for 27. Cosmos 1408 90th percentile paired deterioration +2914.74 km. Fit only on training objects in future. S02 use existing Hybrid equations, injected impulse and individual areas, explicitly synthetic atmosphere.

S02 Implemented research.simulator. Running default synthetic scenario, seed 7, 12 fragments, 10 m/s RMS. Per-fragment checkpoints under results/simulator-v1/seed7-n12-rms10. Reissue python -m research.simulator to resume.

S03 Default synthetic run completed and viewer generated. 87 tests passed, one cache warning. Median 24h errors 6335.63 m fixed and 164.31 m individual. Wrong density left error nearly unchanged but median absolute ratio error rose from 1.73% to 25.39%. Verify resume and viewer before handoff.

S03 verified. Replayed all H26 annual receipts, restored 12 fragment checkpoints, exercised 144 viewer steps in Node with simulated controls, verified 479 links and 11 notebook cells. No commit or push.
- [x] S04aÃ¢â‚¬â€œf Own-model tuning, sealed evaluation and report. Use results/s04-v1 locally.
- [x] S04g Test prefix-only initial-state estimation jointly with the existing fragment selector. Follow the final handoff below before S05.
- [x] S05 Synthetic breakup and tracking sensitivity across seeds, release uncertainty and observation schedules.
- [x] S06 Controlled encounter simulator and closest-approach tests before any probability claim.

S04a Protocol written. Exclude 94 overlapping historical IDs. Fit 146, reserve 24 new objects per early cloud. Defer all visualization. Local research only, no git operations requested.

- S04b Verified G inputs, isolated 146 fit and 72 test IDs. Extracting prefixes.

- S04c control seed 0 complete, 120 epochs. results\s04-v1\fit\control-0.pt

- S04c control seed 1 complete, 120 epochs. results\s04-v1\fit\control-1.pt

- S04c control seed 2 complete, 120 epochs. results\s04-v1\fit\control-2.pt

- S04c control seed 3 complete, 120 epochs. results\s04-v1\fit\control-3.pt

- S04c control seed 4 complete, 120 epochs. results\s04-v1\fit\control-4.pt

- S04c tail seed 0 complete, 120 epochs. results\s04-v1\fit\tail-0.pt

- S04c tail seed 1 complete, 120 epochs. results\s04-v1\fit\tail-1.pt

- S04c tail seed 2 complete, 120 epochs. results\s04-v1\fit\tail-2.pt

- S04c tail seed 3 complete, 120 epochs. results\s04-v1\fit\tail-3.pt

- S04c tail seed 4 complete, 120 epochs. results\s04-v1\fit\tail-4.pt

- S04c Both selectors trained. Ten checkpoints and choices frozen before propagation.

- S04d Verified 12/72 fragment checkpoints.

- S04d Verified 24/72 fragment checkpoints.

- S04d Verified 36/72 fragment checkpoints.

- S04d Verified 48/72 fragment checkpoints.

- S04d Verified 60/72 fragment checkpoints.

- S04d Verified 72/72 fragment checkpoints.

- S04e Saved equal-cloud metrics, component diagnostics and paired 10,000-draw ranges.

S04e Decision retained control. Tail penalty reduced average cloud p90 but increased average median. 89 tests passed. Audit common failure 29745, normalization, frozen seed replay and concentration before report.

- S04f Verified frozen sources, fit-only statistics and all ten seed decisions. Saved launch geometry audit.

S04f handoff complete. S04_RESULTS.md and internal manuscript updated. Verified ten saved seeds, fit-only normalization and 576 scores. 89 tests, 486 links and 11 notebook cells passed before final README/task links. No active runs. Local only. The control selector is retained. Do not choose a new loss using the 72 scored outcomes.

### New-chat handoff
- Read TASKS.md first, then README.md, ARCHITECTURE.md, S04_PROTOCOL.md and S04_RESULTS.md. Source of truth is Z:\Major with local caches. Use Python 3.11 with PYTHONPATH=.deps and OMP_NUM_THREADS=1. No new downloads needed for S04g.
- S04g1 audit prefix state, timing, conditioning and along-track residuals on training data. Freeze an initialization ablation before scoring. Keep G, pilots, extensions and S04 evaluation IDs excluded from fresh evaluation. Keep all held-out objects out of fitting. Reserve an independent event for later. Use a new output directory and preserve sealed S04 sources.
- S04g2 compare physical prefix state fitting, existing learned area and their combination with unchanged initialization. Use identical targets and weather, paired statistics, extreme errors, failures and selection counts. Save intermediate outputs and log each milestone here. Then assess transfer, S05 breakup and S06 encounter work sequentially. No new visual work, commits or pushes unless requested.

S04g1 started. From Z:\Major use $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1' throughout. python -m research.s04g_state on results/s04-v1/train.csv (146 fit IDs, all early clouds, deterministic fixed area) and clean tracks/weather. Save results/s04g-v1/audit/{id}.json, audit.csv and audit/complete.json. Reserve final two days for prefix validation. Compare full versus seven-day backward linearized orbital fits. No fresh scores until protocol freeze.

S04g1 complete. Receipt verified for 146 x 2 prefix tests, no forward failures. Median gap 2.48 days. Raw median 17.350 km, longer history 14.951, seven days 13.714. Seven-day median scaled condition 9.75, 89/135 usable hit a limit, 6 sparse and 5 unstable. Choose seven days for lower median and fewer fallbacks. Longer window had better p90. See S04G_PROTOCOL.md.
S04g2a freeze via python -m research.s04g_freeze using results/s04-v1 control 0Ã¢â‚¬â€œ4 and pilot joint 0 on catalogue-reference/events-30d.csv and data/raw/gp-annual CSVs. Expect results/s04g-v1/frozen.json and choices.csv, 32 per early cloud plus 48 Cosmos 1408 transfer. No transfer tuning.

S04g2a complete. 144 features and choices sealed. Available 1417/222/743/1292 respectively. S04g2b python -m research.s04g_score uses those choices, sequential early and transfer panels, eight variants including joint seed 0, same control seeds, expect results/s04g-v1/{early,transfer}/complete.json and individual.csv. Resume same command.

- S04g2b early verified 24/96 checkpoints.

S04g2c after both receipts run python -m research.s04g_report on results/s04g-v1, paired seed 407, all folds. Expect summary.csv, contrasts.csv, audit of extreme cases and report.json. Test via python -m pytest -q tests.

- S04g2b early verified 48/96 checkpoints.

- S04g2b early verified 72/96 checkpoints.

S04g tests 3/3 pass (reverse replay, scale/bounds, sparse/domain and driver cutoff). S04g2d exploratory diagnostics after report via python -m research.s04g_diagnose on both panels, deterministic control and fixed. Save results/s04g-v1/diagnostics.csv and diagnostics.json. Inspect sign changes of fitted p under area changes, paired changes by clipping, and extreme geometries. No tuning.

- S04g2b early verified 96/96 checkpoints.

- S04g2b early complete 768 scores, 0 forward failures.
S04g regression suite 92 passed, one offline Astropy cache permission warning.

- S04g2b transfer verified 24/48 checkpoints.

- S04g2b transfer verified 48/48 checkpoints.

- S04g2b transfer complete 384 scores, 8 forward failures.

S04g2cÃ¢â‚¬â€œd complete. Verified 1152 scores. Failed gate, retain original selector within early clouds only. Primary median change +20.09 km [-45.02,62.11], transfer +53.07 [0,124.44]. S04g2e run python -m research.s04g_failure on transfer failures 50052 and 50064 with frozen control areas and fixed, 60/30 s. Save results/s04g-v1/replay.csv and replay.json. Post hoc mechanism check only.

S04g2e complete. All eight replay paths checked. Both large areas approached the altitude floor at both step sizes while fixed completed. S04G_RESULTS.md saved. S04g complete for this protocol. No transfer deployment. Keep later force/state work separate.
S05aÃ¢â‚¬â€œb synthetic sensitivity only, justified by the inability to identify state and drag on real catalogue histories. See S05_PROTOCOL.md. python -m research.s05_release, seeds 11Ã¢â‚¬â€œ13 x 12 fragments, no fitted catalogue weights, clean/index.json timing audit. Expected results/s05-v1/timing.csv, individual.csv, summary.csv, complete.json. No collision probability claims.
S05a timing.csv saved. Zero of 5896 indexed objects had three observations in 30 h from event date midnight. Six had three within six hours of first record. Physical validation blocked by missing early measurement histories. Continue synthetic stress tests only.
S05b checkpoints ongoing. Verify known recovery via python -m pytest -q tests/test_s05.py (noiseless synthetic, fixed inputs).
S05b noiseless recovery test passed. Seed 11 checkpoints present. Require complete.json before interpreting. S06 contingent on a separate geometric benchmark with prescribed states, independent of S04g forecasts and S05 catalogue validation.

S05b complete. Receipt and counts verified, 216 fits, 0 optimizer failures and 9 area limits (all delayed). Median endpoint 171.8 m dense, 296.8 hourly, 1258.2 late, 6741.2 wrong release. No real-cloud recovery claim. S06a deterministic benchmark only under S06_PROTOCOL.md. python -m research.s06_encounter, no seeds/folds, known circular states, expect results/s06-v1/encounters.csv and complete.json. Verify all tests via python -m pytest -q tests.
S06a completed 11/11 known-geometry tests, nine interior and two boundary. All three geometric contacts missed by 60 s sampling and recovered by refinement. See S06_RESULTS.md. No operational screening or probability claim.

S06b / final verification. 95 tests passed, one Astropy cache permission warning. README, S04G_RESULTS.md, S05_RESULTS.md, S06_RESULTS.md and PAPER_DRAFT.md updated. Verify links and SHA256 receipts for audit, both score panels, report, diagnostics, replay, S05 and S06. No uploads or commits.

### Handoff after S06
- [x] S07a Return to the own numerical model. First use the 146 training histories only. Audit forward and reverse residual curvature versus altitude and effective area, finite-difference stability, projected phase wrapping and drag-state conditioning. Compare a regularized joint force/state estimator against unchanged control with independent validation segments. Freeze the next protocol before new outcomes. Keep the S04g panels out of fitting and fresh selection. Do not assume the clipping subgroup predicts improvement.
- [x] S07b Reserve additional unused objects and a distinct event for further transfer. Prioritize reducing the extreme low-altitude errors over deployment. Cosmos 1408 is already inspected. Preserve the negative results. No additional downloads needed for S07a.
- [ ] S05 real verification requires early time-tagged observations, parent state, release uncertainty and selection information, unavailable in current catalogue histories. S06 beyond geometry requires validated relative-state uncertainty, independent encounter data and radii before probability claims. E06 physical scale, E10 literature and review tasks remain open. No visual work, H-series tuning, commits or pushes unless requested.
Closeout verified all eight output receipts by SHA256 and links in README, TASKS and all three new reports. No active runs. Resume S07a with a new tag and record the command before execution.

S07a1 started. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. python -m research.s07_crossfit using results/s04-v1/train.csv and results/area-v2/features only for the 146 training IDs. Three stratified object folds, S04 control seeds 0Ã¢â‚¬â€œ4 each. Expect results/s07-v1/crossfit/complete.json and choices.csv, 15 checkpoints. No S04 or S04g evaluation objects.

- S07a1 fold 0 trained on 96, held 50.

- S07a1 fold 1 trained on 97, held 49.

- S07a1 fold 2 trained on 99, held 47.

S07a1 complete, 50/49/47 held rows and 15 checkpoints. S07a2 python -m research.s07_orbit on results/s07-v1/crossfit/choices.csv, same folds, deterministic propagation. Save results/s07-v1/orbit/{id}.json and complete.json, individual.csv and audit.csv. Reissue to resume.

- S07a2 25/146 forecasts and grid replays checked.

- S07a2 50/146 forecasts and grid replays checked.

S07b0 independent data preparation while S07a2 runs. No forecast outcomes. python -m research.s07_reserve using data/raw/space-track/satcat.csv and tle2024.txt.zip, 2024-140 CZ-6A, first 120 days only, deterministic hash order. Save results/s07-v1/reserve/complete.json. Keep first 48 eligible, plus 24 new per early cloud outside prior exclusions. Freeze comparison after training audit and before scoring.

- S07a2 75/146 forecasts and grid replays checked.

- S07a2 100/146 forecasts and grid replays checked.

S07a3 python -m research.s07_report after orbit/complete.json. Paired seed 707 across 146 validation objects, horizons 7 and 30. Expect results/s07-v1/orbit/report.json, summary.csv, paired.csv and strata.csv. Tests via python -m pytest -q tests/test_s07.py.

- S07a2 125/146 forecasts and grid replays checked.

- S07a2 verified 1064 forecasts and 4 failures.

- S07b0 sealed 72 early and 48 CZ-6A 2024 objects. No outcomes scored.

S07a3 complete. Tests 3 passed. 146 exact grid replays within tolerance. Primary median delta Ã¢Ë†â€™93.36 km [Ã¢Ë†â€™130.46,Ã¢Ë†â€™19.52], p90 +764.41 [Ã¢Ë†â€™1766.02,+978.43]. Low-perigee n=10. Regressions after area reductions on 33985,34288,34336,33812,34278. State alone met point nomination criteria, coupled missed tail criterion. S07b1 python -m research.s07_freeze on reserve/selected.csv, original S04 full control seeds 0Ã¢â‚¬â€œ4, save results/s07-v1/frozen/complete.json. See S07B_PROTOCOL.md.

- S07b1 120 prefix choices and protocol frozen.

S07b2 python -m research.s07_validate on frozen/choices.csv. Unchanged seeds and propagation, descriptive fixed comparator and 550 km guard, paired seed 707. Expect early and transfer complete.json and report.json under results/s07-v1. Reissue identical command on interruption.

- S07b2 early 24/72 checked.

- S07b2 early 48/72 checked.

S07c after forecasts run python -m research.s07_audit. Verify 15 fold checkpoints and 5 original controls, normalization, selected IDs and branch identity. Replay control and coupled on worst successful guarded miss per fresh panel and every failed validation ID with independent fast_forecast 30 s implementation. Save results/s07-v1/checks/{id}.json, replay.csv, complete.json. Diagnostic only. Full suite python -m pytest -q tests.

- S07b2 early 72/72 checked.

- S07b2 early 804 scores, 0 failures.

- S07b2 transfer 24/48 checked.

- S07b2 transfer 48/48 checked.

- S07b2 transfer 558 scores, 5 failures.

S07b2 and S07c complete. 804 + 558 validation scores, zero early failures and 5 on transfer ID 61342. All 20 weights and normalized decisions verified. Independent 30/60 s replay both fail after day 27 on that ID. 100 tests passed (one offline cache warning). Guard fails early, passes 2024 panel only against selector. S07d post hoc python -m research.s07_sensitivity, inputs early and transfer individual.csv, paired seed 707 plus origin-week blocks seed 708, save results/s07-v1/sensitivity/complete.json. Compare fixed and area-only directly to avoid overinterpreting weak control. No retuning.
S07d complete. Against fixed the 2024 guarded median difference Ã¢Ë†â€™361.1 km [Ã¢Ë†â€™1080.6,+880.6]. Seven origin-week range also crosses zero. No universal replacement. S07_RESULTS.md written. S07e verify linked local results and all stage receipts, update manuscript and handoff.

S07e complete. Verified hashes for 18 input, completion and report receipts. All local links in the two protocols, results, README and TASKS resolve. Latest transfer origin plus 31 days predates the 120-day cut. 100 tests passed, one offline Astropy cache warning. All work local. No running jobs.

### Resume after S07
- [x] S08a Own-model development. Read S07_PROTOCOL.md, S07B_PROTOCOL.md and S07_RESULTS.md. Compare the incremental value of individual area correction against common scale correction on training objects only, using time-safe controls and out-of-fold predictions. Include state-only and fixed drag, matched force and optimizer budgets. Track area saturation, low perigee, high curvature, phase ambiguity and extreme errors. Save a protocol and log exact commands before execution. Use a new tag. No manual download required.
- [x] S08b Freeze before new tests. Exclude G, pilot, extensions, S04, S04g and all S07 validation IDs. August 2024 CZ-6A has now been inspected. Additional objects there can test within-event replication only. Keep genuinely independent event testing separate. No probability inference, H calibration or visual work. Earlier real breakup validation and physical identifiability dependencies remain open. Do not commit or push without explicit user direction.

S08a1 started. From Z:\Major set $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. python -m research.s08_fit dev on results/s04-v1/train.csv and area-v2/features. Forward fold 41 Fengyun to 105 combined 2009 fragments, seeds 0Ã¢â‚¬â€œ4. Expect results/s08-v1/dev/model/complete.json and choices.csv. See S08_PROTOCOL.md.

- S08a1 control seed 0 complete, 120 epochs. results\s08-v1\dev\model\fit\control-0.pt

- S08a1 control seed 1 complete, 120 epochs. results\s08-v1\dev\model\fit\control-1.pt

- S08a1 control seed 2 complete, 120 epochs. results\s08-v1\dev\model\fit\control-2.pt

- S08a1 control seed 3 complete, 120 epochs. results\s08-v1\dev\model\fit\control-3.pt

- S08a1 control seed 4 complete, 120 epochs. results\s08-v1\dev\model\fit\control-4.pt

- S08 dev 41 training and 105 chronological decisions verified.

S08a1 complete. Five weights and 105 out-of-time decisions verified. S08a2 python -m research.s08_prefix dev on dev/model/choices.csv and clean tracks. Same seeds, deterministic prefix solves. Expect results/s08-v1/dev/prefix/complete.json and decisions.json. Reissue on interruption.

- S08 dev 32/105 prefix checkpoints verified.
S08a3 after prefix receipt run python -m research.s08_score dev, same forward fold, seven variants at 7 and 30 days. Expect results/s08-v1/dev/scores/complete.json and coverage.csv. Check selector against held grid costs.

- S08 dev 64/105 prefix checkpoints verified.
S08a checks python -m pytest -q tests/test_s08.py, synthetic clock, shared correction and constraints.

- S08 dev 96/105 prefix checkpoints verified.

- S08 dev froze 105 prefix fits, 91 with 3+ donors.

- S08 dev 24/105 forecast checkpoints checked.

- S08 dev 48/105 forecast checkpoints checked.

S08a2 done, 105 prefixes, 91 with 3+ donors, 2 tests passed. S08a4 python -m research.s08_report dev after score receipt. Object bootstrap 808 and shared calendar-week resampling 809 on both clouds. Expect results/s08-v1/dev/report/complete.json.

- S08 dev 72/105 forecast checkpoints checked.

- S08 dev 96/105 forecast checkpoints checked.

- S08 dev 1372 scores, 6 failures.

- S08 dev summaries, strata and paired intervals verified.

S08a3Ã¢â‚¬â€œ4 complete. All 105 selector grid replays passed. 1372 development scores, six 30-day penalties on 34444. Individual minus shared median Ã¢Ë†â€™11.63 km [Ã¢Ë†â€™127.91,+57.30], no advance. S08b protocol frozen before preparation. S08b0 python -m research.s08_micro using data/raw/space-track/satcat.csv and tle2019.txt.zip, deterministic 2019-006 cohort. Expect results/s08-v1/micro_source/complete.json. No training on 2019 or 2024 objects.

S08b0 interrupted by strict transfer_data.extract rejecting a malformed member pair. Preserve micro_source/inputs.json and .part. Retry python -m research.s08_import with same source and dates, new micro_checked directory, audit rejected records using short-pair rule in debris/import_spacetrack.py. Keep malformed records out and account for every first line.

- S08b0 MICROSAT-R 129 SATCAT members, 120 tracks.

S08b0 checked import completed. 19040 pairs, 4927 both lines 68 characters (checksum field absent), 120 tracks. Before scoring micro audit impact of checksum exclusion. S08b1Ã¢â‚¬â€œ3 python -m research.s08_run collision then python -m research.s08_run transfer. Inputs 2009/2010 GP, S07 reserve, S08 dev and S04 weights, seeds 0Ã¢â‚¬â€œ4, protocol S08B. Outputs results/s08-v1/{collision,transfer}/{selection,model,prefix,scores,report}/complete.json. Reissue corresponding command to resume.

- S08 results\s08-v1\collision 64 prefixes selected independently of endpoint availability.

- S08 collision 41 training and 64 chronological decisions verified.

- S08 collision 32/64 prefix checkpoints verified.
S08b0.1 before micro scoring run python -m research.s08_lengths using the same tle2019.txt.zip, include 68-column observations with intact fields as sensitivity. Compare epochs to strict import, keep both variants separate. Save results/s08-v1/micro_inclusive/complete.json and changes.csv. No fill or inferred measurements.

- S08 collision 64/64 prefix checkpoints verified.

- S08 collision froze 64 prefix fits, 50 with 3+ donors.

- S08 collision 24/64 forecast checkpoints checked.

- S08 collision 48/64 forecast checkpoints checked.

- S08 collision 119 scores, 0 failures.

- S08 collision summaries, strata and paired intervals verified.

- S08b0.1 4927 short rows, 367 duplicated strict epochs.

- S08 results\s08-v1\transfer 64 prefixes selected independently of endpoint availability.

- S08 transfer 146 training and 64 chronological decisions verified.

- S08 transfer 32/64 prefix checkpoints verified.

- S08 transfer 64/64 prefix checkpoints verified.

- S08 transfer froze 64 prefix fits, 54 with 3+ donors.

- S08 transfer 24/64 forecast checkpoints checked.

- S08 transfer 48/64 forecast checkpoints checked.

- S08 transfer 756 scores, 0 failures.

- S08 transfer summaries, strata and paired intervals verified.

S08b1Ã¢â‚¬â€œ3 original runs complete. 2009 17 seven-day matches and no 30-day matches. CZ-6A 51 matches at 30 days, Ã¢Ë†â€™711.8 km interval crossing zero. Original rank re-use risks selection bias. See S08_SUPPLEMENT.md. S08c1 run python -m research.s08_extra strict then python -m research.s08_extra inclusive. Same 146 fit weights seeds 0Ã¢â‚¬â€œ4, MICROSAT-R first 240 days, results/s08-v1/{strict,inclusive}/transfer/report/complete.json. S08c2 run python -m research.s08_extra reordered then python -m research.s08_extra repeat2024, new salted hash, same chronological collision and transfer weights. Expect results/s08-v1/reordered/collision/report/complete.json and repeat2024/transfer/report/complete.json.

- S08 results\s08-v1\strict\transfer 89 prefixes selected independently of endpoint availability.

- S08 transfer 146 training and 89 chronological decisions verified.

- S08 transfer 32/89 prefix checkpoints verified.

- S08 transfer 64/89 prefix checkpoints verified.

- S08 results\s08-v1\reordered\collision 96 prefixes selected independently of endpoint availability.

- S08 transfer froze 89 prefix fits, 48 with 3+ donors.
S08c3 python -m research.s08_rank on original S08 panels, all viable prefix tracks by prior rank, no forecasting. Expect results/s08-v1/rank/complete.json and coverage.csv. Compare prior exclusions among early ranks versus entire risk set.

- S08 transfer 24/89 forecast checkpoints checked.

- S08c3 verified original rank and match depletion in three clouds.

- S08 transfer 48/89 forecast checkpoints checked.
S08c2 interrupted before model inference. Loader resolves dev/model as one key in the isolated folder. Preserve sealed source. Stage identical norm.json and five control weights in reordered/dev/model, compare SHA256 to dev/model, reissue same commands. No refitting or reselection.

- S08 transfer 72/89 forecast checkpoints checked.

- S08 collision 41 training and 96 chronological decisions verified.

- S08 transfer 910 scores, 123 failures.

- S08 transfer summaries, strata and paired intervals verified.

- S08 collision 32/96 prefix checkpoints verified.

- S08 results\s08-v1\inclusive\transfer 92 prefixes selected independently of endpoint availability.

- S08 transfer 146 training and 92 chronological decisions verified.

- S08 collision 64/96 prefix checkpoints verified.
S08c4 strict MICROSAT-R 61 thirty-day matches, 11 individual failures. Run python -m research.s08_failures using frozen strict individual parameters, all failed 30-day IDs. Independent fast_forecast at 60 and 30 seconds, track last successful radius. Expect results/s08-v1/failures/replay.csv and complete.json. No parameter changes.

- S08 transfer 32/92 prefix checkpoints verified.

- S08 collision 96/96 prefix checkpoints verified.

- S08 collision froze 96 prefix fits, 86 with 3+ donors.

- S08 transfer 64/92 prefix checkpoints verified.

- S08 collision 24/96 forecast checkpoints checked.

- S08 transfer froze 92 prefix fits, 51 with 3+ donors.

- S08 collision 48/96 forecast checkpoints checked.

- S08 collision 72/96 forecast checkpoints checked.

- S08 transfer 24/92 forecast checkpoints checked.

- S08 collision 96/96 forecast checkpoints checked.

- S08 collision 966 scores, 0 failures.

- S08 transfer 48/92 forecast checkpoints checked.

- S08 collision summaries, strata and paired intervals verified.

- S08 transfer 72/92 forecast checkpoints checked.

- S08 results\s08-v1\repeat2024\transfer 64 prefixes selected independently of endpoint availability.

- S08 transfer 146 training and 64 chronological decisions verified.

- S08 transfer 973 scores, 121 failures.

- S08 transfer summaries, strata and paired intervals verified.

- S08 transfer 32/64 prefix checkpoints verified.

S08c2 reordered complete: 96 prefixes, 70 matches at 30d, no failures, individual minus shared Ã¢Ë†â€™89.18 km [Ã¢Ë†â€™179.66,+55.69]. Retain original zero-match result. Added python -m research.s08_reordered as reproducible wrapper staging identical checkpoints. S08d audit all panels after completion via python -m research.s08_check. Replay normalized seed decisions, verify donor timestamps, conditional states and all receipts, save results/s08-v1/checks/complete.json. Full regression python -m pytest -q tests.

- S08 transfer 64/64 prefix checkpoints verified.

- S08 transfer froze 64 prefix fits, 51 with 3+ donors.

- S08 transfer 24/64 forecast checkpoints checked.

- S08 transfer 48/64 forecast checkpoints checked.

- S08 transfer 756 scores, 1 failures.

- S08 transfer summaries, strata and paired intervals verified.

S08c1 done. 2019 strict and inclusive 89/92 prefixes, 61/63 30-day matches, neither supports individual advantage. S08e retrospective weather check after outcome inspection. python -m research.s08_weather, all 61 strict 30-day pairs, unchanged individual, shared, fixed states and areas, recorded drivers only as diagnostic, same penalty. Expect results/s08-v1/weather/complete.json. No model tuning.

- S08e 61 strict MICROSAT-R cases, recorded-weather sensitivity saved separately.
S08c2 repeat2024 complete. 53 30-day matches. Individual Ã¢Ë†â€™246.7 km vs shared but +342.8 where supported. One neutral failure 60640. All 104 tests passed with one Astropy cache warning. S08d includes separate S08e weather and S08c4 receipts.
S08e complete. Future weather lowered individual median but retained all 11 failures and added one. No operational weather claim. S08d verifying sealed artifacts.

- S08d verified 5852 scores across seven panels including sensitivity runs.

S08c4 complete. All 11 strict MICROSAT-R 30-day individual failures reproduced at 60 and 30 s. Ten lower-bound trajectories, one high apogee (44154). Nine angle fallbacks. S08d complete. 5852 method-horizon scores including repeated archives and 251 failure penalties. No pooled inference. All 104 tests passed with one cache warning. S08_RESULTS.md, paper and README updated. No commit or push.

### Resume after S08
- [x] S09a Prioritize physical validity at low altitude. Read S08_RESULTS.md, S08_PROTOCOL.md, S08B_PROTOCOL.md and S08_SUPPLEMENT.md. Keep all S08 scores and both imports. Begin with training histories and controlled synthetic eccentric orbits. Test whether density averaging and fixed effective area explain the early simulated altitude exits. Compare pointwise versus current orbit-averaged density, perigee sampling and relative-velocity assumptions. Separate high-apogee domain exits from rapid simulated decay. Predeclare tests and log exact commands before execution. Avoid optimizing to MICROSAT-R failures.
- [x] S09b Test a causal estimator using shorter historical intervals for phase-ambiguous tracks, with independent prefix validation and identical force budgets. Keep original and supplemental S08 objects excluded from new selection. Use a new hash namespace and audit coverage before scoring. Do not confuse catalogue censoring with decay. 2019 MICROSAT-R and both CZ-6A samples have been inspected. E06 identification, S05 real verification and S06 uncertainty remain open. No H calibration, visual work, Git commits or pushes unless requested. No downloads needed for S09a.

S09a1 started. Z:\Major, $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s09_physics using results/s07-v1/orbit/audit.csv rows from results/s04-v1/train.csv below 500 km, clean tracks and weather, and deterministic synthetic fixtures. No held evaluation IDs, fitting or random seeds. Expect results/s09-v1/physics/{id}.json, impulse.csv, trajectories.csv, complete.json. See S09_PROTOCOL.md.

- S09a1 5/23 physics checkpoints verified.

- S09a1 10/23 physics checkpoints verified.

- S09a1 15/23 physics checkpoints verified.
S09a2 check coordinate accuracy, orbit geometry and energy via python -m pytest -q tests/test_s09.py. Analyze after first receipt via python -m research.s09_summary, same ten and 13 orbits, paired object seed 909, results/s09-v1/diagnostics/complete.json.

- S09a1 20/23 physics checkpoints verified.

- S09a1 verified 164 trajectories, 30 domain exits.

S09a1Ã¢â‚¬â€œ2 complete. 164 runs, 30 exits including repeated controls. Profile replay max 0.71 mm. Local density at frozen selector areas reduced median 3369 to 1874 km but increased p90, interval on median crossed zero. Fixed worsened on 9/10. All synthetic local statuses agreed, but endpoint changes reached 37.4 km and exit shift 81 min. S09a3 exploratory numerical check python -m research.s09_refine. Repeat 20 local training trajectories at 30 s and half blocks, plus 24 in-domain synthetic local at 30 s original blocks to isolate effects. Same drivers, no tuning, save results/s09-v1/refine/complete.json.

S09b1 frozen S09B_PROTOCOL.md. python -m research.s09_arcs dev with neutral 0.08 and 146 S04 training tracks only, last two days withheld, no neural inputs. Save results/s09-v1/dev/{id}.json and complete.json. Fixed physical driver and deterministic solver. Prepare fresh panels separately, no new outcomes for tuning.

- S09b dev 32/146 arc fits checked.

- S09b dev 64/146 arc fits checked.

- S09b dev 96/146 arc fits checked.

- S09b dev 128/146 arc fits checked.

- S09b dev 146 decisions saved. Development scores in this run 730.

S09a3 complete. All 44 checks kept status, 30 s training medians 1873 and 5781 km; synthetic fixed-step block sensitivity up to 4980 s in exit time. No local density deployment. S09b2 python -m research.s09_select, 32+32 2009 and 64 CZ-6A 2024 per S09B_PROTOCOL.md, chronological S08 seeds 0Ã¢â‚¬â€œ4. Save results/s09-v1/selection/ids.json before coverage.csv then complete.json. S09b3 run python -m research.s09_arcs collision and python -m research.s09_arcs transfer, identical frozen validation filters, per-panel complete.json before scoring.

- S09b2 128 IDs locked. Matches 7d 103, 30d 103.

- S09b collision 32/64 arc fits checked.

S09b1 complete. 730 dev scores, no failures. Raw/full/last/segmented pooled medians 16.20/7.53/6.05/6.43 km. S09b2 locked 128 IDs, 103 labels at each horizon before scoring. S09b4 after both panel fits run python -m research.s09_score, same seeds and weather. Save results/s09-v1/{collision,transfer}/scores/complete.json with all failures. Resume same command.

- S09b collision 64/64 arc fits checked.

- S09b collision 64 decisions saved. Development scores in this run 0.

- S09b transfer 32/64 arc fits checked.

- S09b transfer 64/64 arc fits checked.

- S09b transfer 64 decisions saved. Development scores in this run 0.

S09b5 python -m research.s09_report, paired seed 909 using frozen dev, collision and transfer scores, osculating perigee subset, phase and domain failures. Expect results/s09-v1/report/complete.json. S09 checks python -m pytest -q tests.

- S09b4 collision 32/64 checked.

- S09b4 collision 64/64 checked.

- S09b4 collision verified 450 scores with 7 failures.

- S09b4 transfer 32/64 checked.

- S09b4 transfer 64/64 checked.

- S09b4 transfer verified 580 scores with 11 failures.

- S09b5 receipts, exclusions, arc fallback, matched coverage and paired differences verified.
S09 tests 109 passed, one new fixture expected the wrong singleton index when scanning backwards over the four-day gap. Confirmed the singleton is index 3 at day 6, not index 2 at day 2. Corrected the test only, added explicit duration check. Rerun python -m pytest -q tests.

S09b3Ã¢â‚¬â€œ5 complete. 450 and 580 scores, 7 and 11 penalties across horizons. Neither panel met the advance criterion. 110 tests passed, one offline cache warning. S09c retrospective diagnostic only. python -m research.s09_failures on all five IDs with any failed validation run. Reproduce full and segmented, cross profile and local density at 60 s with raw fixed 0.02 and recheck the local full branch at 30 s, no refitting. Verify S07 full estimator equivalence on failed cases. Save results/s09-v1/exits/complete.json.

S09c complete. All 35 replays checked. Four full fits still exit with local density, one completes above 12000 km. Fixed raw controls all complete. No model changes. S09d post hoc along-track audit with python -m research.s09_along on locked collision and transfer scores at both horizons, common full and segmented successes only. Save pooled absolute transverse errors and transverse fraction by chord length under results/s09-v1/along. Deterministic. Verify SHA-256 receipts and report links and run python -m pytest -q tests before handoff.

## S09 closeout and next research step

- [x] S09c Replayed all five failed object-horizon pairs. Preserve results/s09-v1/exits. No post hoc fallback.
- [x] S09d Common-success along-track audit saved to results/s09-v1/along/transverse.csv. Checked 1,228 SHA-256 entries in 23 receipts, report links and 110 tests (one Astropy cache warning). See [S09 results](S09_RESULTS.md). Keep the full estimator as reference. Neither density replacement nor segmentation advances. S09 used existing learned weights and saved per-object estimation checkpoints.
- [x] S10a Read S09 protocols, results, research/s09_arcs.py, s09_density.py and S07 orbit implementation. Predeclare a training-only factorial comparison separating state-only, area-only and coupled updates, with known perturbations on synthetic histories and withheld prefix tails on the 146 training IDs. Measure signed phase drift, radial and normal errors, conditioning, total distance and domain exits. Check whether nonlinear re-evaluation with a bounded trust region helps before adding learned corrections. Keep a common force budget, weather cutoff and causal features. Log exact commands, decisions and checkpoints before and after each run.
- [x] S10b Only after development, freeze the candidate and criteria before any fresh evaluation. Exclude every prior panel including all 128 IDs in results/s09-v1/selection/ids.json even without labels. Audit event independence and availability. No new download needed to begin S10a. E06 physical identification, S05 real breakup verification and S06 uncertainty remain open. Keep H and presentation work parked.

S10a1 protocol recorded in S10_PROTOCOL.md before execution. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s10_fit synthetic then python -m research.s10_fit dev. Deterministic 27 controls and 146 S04 training IDs on S09 withheld tails. Expect results/s10-v1/{synthetic,dev}/inputs.json, per-ID JSON estimates, individual.csv, audit.csv and complete.json. No fresh evaluation.

- S10a synthetic 162 scores verified.

S10a2 run python -m pytest -q tests/test_s10.py and python -m research.s10_report after both fit receipts. Compare to results/s09-v1/dev/individual.csv and save results/s10-v1/report/{summary,paired,changes}.csv and complete.json. Paired pooled bootstrap with within-cloud sampling seed 1010.

- S10a dev 32 checked.

- S10a dev 64 checked.

- S10a dev 96 checked.

- S10a dev 128 checked.

- S10a dev 876 scores verified.

- S10a2 verified S09 equivalence, loss checks, fallback and paired reports.

S10a2 complete. 4 targeted tests passed, 1038 scores, no domain failures. Refinement median change Ã¢Ë†â€™0.00496 km [Ã¢Ë†â€™0.04804, +0.07813] fails advance. S10b preserve fresh labels. Post hoc python -m research.s10_audit on the same dev rows only. Inspect active constraints and consecutive osculating semimajor axis differences at the origin versus history and held tail. Verify exclusion list and remaining counts using prior manifests only. Save results/s10-v1/audit and run python -m pytest -q tests.

- S10b audited existing manifests and development constraints only.

## S10 closeout

- [x] S10a and S10b complete under the conditional development rule. No candidate qualified for fresh evaluation. Preserve results/s10-v1 including audit/blocked.json. 114 tests passed with one Astropy cache warning. Verified 562 SHA-256 entries. No fresh labels or new weights. See [S10 results](S10_RESULTS.md).
- [x] S11a Predeclare training-only final observation sensitivity. Compare the coupled baseline with leave-last-out prediction to the origin and a robust initialization using historical innovations only. Keep forecast origin and weather cutoff identical. Include uncontaminated controls, injected isolated errors and genuine drag changes. Test short and sparse cases, bound saturation, phase ambiguity, and common-budget alternatives. Preserve penalties. Log commands and checkpoints before each run.
- [x] S11b Require a frozen candidate and decision rule before fresh evaluation. Carry forward S10 exclusions, verify independence and target availability separately. The reserve is within familiar events. E06 physical identification, S05 real tracking and S06 uncertainty remain open. No manual download needed for S11a.

S11a1 predeclared S11_PROTOCOL.md. From Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1' run python -m research.s11_origin synthetic then python -m research.s11_origin dev. Inputs are 42 deterministic controls and 146 training IDs only. Save results/s11-v1/{synthetic,dev}/{inputs.json, per-ID JSON, audit.csv, individual.csv, complete.json}. No fresh targets.

S11a2 verification. Run python -m pytest -q tests/test_s11.py and python -m research.s11_report after both fit receipts. Use results/s10-v1/dev and audit, results/s11-v1/dev and synthetic. Save paired bootstrap seed 1111, per-object changes, decision, summaries and hashes to results/s11-v1/report. Check whether requiring a valid full fit affects any sparse guard decisions.

- S11a synthetic 32 checked.

- S11a synthetic 210 scores verified.

- S11a dev 32 checked.

- S11a dev 64 checked.

- S11a dev 96 checked.

- S11a dev 128 checked.

S11a2 gate and weather unit checks passed (10). S11b run python -m pytest -q tests including a paired sampling regression. Check all S11 receipts and freeze the decision without retuning on 36082.

- S11a dev 730 scores verified.

S11a2 first report stopped before aggregation due to duplicate prior field name for status and score. Keep partial report/inputs.json. Rename status to prior_status and rerun python -m research.s11_report into report-v2 on unchanged scores and thresholds.

- S11 verified prior baseline and decision. Advance False.

S11a2 report-v2 complete. Primary guard fails on median interval and p90. 125 tests passed with one Astropy cache warning. S11b diagnostic only. Run python -m research.s11_replay for the sole switch 29908 and the previously observed worst case 36082, deterministic 3 stored starts Ãƒâ€” 2 areas at the same target time from dev. Verify original scores on the diagonal. Save results/s11-v1/replay/individual.csv and receipts. No threshold adjustment or new selection.

S11b replay complete. Verified 419 SHA-256 entries across eight current receipts. Final post-report check python -m pytest -q tests and report link check. No new evaluations warranted.

## S11 closeout

- [x] S11a and S11b complete. [S11 results](S11_RESULTS.md) and paper updated. 125 tests passed, one Astropy cache warning. Retain S10 coupled baseline and results/s10-v1/audit/blocked.json. Use results/s11-v1/report-v2, ignore incomplete report/. No threshold retuning or fresh labels.
- [x] S12a Prioritize actual integrated ML training. Review S04 encoder, original joint pilot, differentiable propagator and S10/S11 baselines. Predeclare train-only split, causal features and drivers, physical parameter bounds, multi-horizon loss, seeds, gradient checks and checkpoint/restart tests. Implement and train a fragment encoder through the propagator with matched fixed and single-head ablations. Save optimizer state, metrics and receipts. Start with local data.
- [x] S12b Compare training validation and tails, ablate learned state and drag contributions, and check leakage and stability before freezing any fresh evaluation. S10 reserve events are familiar. E06 identification, S05 tracking and S06 uncertainty remain open. Keep H and presentations deferred.

S12a1 predeclared S12_PROTOCOL.md. Z:\Major, $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s12_data on S04 train IDs using cached area-v2 prefix features, clean tracks and weather. New salted within-cloud 116/30 development split. Save results/s12-v1/data/{split.csv, per-ID json, coverage.csv, inputs.json, complete.json}. No previous cost columns, weights or fresh labels.

S12a2 run python -m research.s12_model to check normalized three-direction complex-step endpoint Jacobian against centered finite differences and the production RK4 solver on the first train ID with both matches, no optimization. Save results/s12-v1/check/{inputs.json,gradient.json,complete.json}. Require <0.5% relative error per column, <1 mm real position disagreement and horizon-independent earlier outputs.

- S12a1 split and coupled starts verified for 146 training histories.

S12a2 gradient check passed for 33812, maximum relative error 5.88e-7, position agreement better than 1 mm. 107/116 train IDs have a day 1 or 3 label. S12a3 run python -m research.s12_train on results/s12-v1/data and check receipts, joint/state/area seeds 12,13, six epochs, 7 batches/epoch. Save fit/{arm}-{seed}/epoch-{1..6}.pt including optimizer, history, norm and fixed choices before scoring. Require exact optimizer reload and next update equality. No validation model selection.

S12a4 first checkpoints saved. Run python -m pytest -q tests/test_s12.py for mask, pooled sequence padding, split order, causal normalization, correction bounds and gradient flow. S12b1 after completion of all six fit receipts run python -m research.s12_score. Verify frozen choices from saved weights, compare both seeds and parameter ensembles to fixed and coupled on train and held IDs at 1, 3, 7 days, real solver. Save results/s12-v1/score/{inputs.json, per-ID JSON, individual.csv, complete.json}. No changes to models.

- S12a3 six models trained and choices frozen. Verified first post-restart update per run.

S12a4 seven new tests passed. S12b2 run python -m research.s12_report after score completion to check availability, choices, tails, training/validation differences and within-cloud paired intervals seed 1212. Save results/s12-v1/report/{summary,paired,changes}.csv, decision.json and receipts. Run python -m pytest -q tests and verify all hashes.

- S12b1 32 score checkpoints verified.

- S12b1 64 score checkpoints verified.

- S12b1 96 score checkpoints verified.

- S12b1 128 score checkpoints verified.

- S12b1 all six networks reproduced frozen choices. 3993 scores verified.

- S12b2 verified paired scores. Advance False.

S12b2 complete. 3993 scores, 132 tests passed, one Astropy cache warning, 967 hash entries checked. Primary interval crosses zero. S12b3 post hoc python -m research.s12_audit. Mask all valid features and compare training normalization and inference, verify saved series endpoints, test the actual learned output-layer gradient on a train object, remove only the largest gain per horizon as sensitivity and report cloud medians. Save audit/gradient.json, sensitivity.csv and receipts. No model or gate changes.

## S12 closeout

- [x] S12a/b [results](S12_RESULTS.md) saved. Six trained models, 36 optimizer checkpoints under results/s12-v1/fit, 252 updates total. 132 tests passed with one Astropy cache warning. All 980 receipt entries verified. Validation masking left train outputs identical. Trained bias gradient relative error 2.18e-6. Median day-3 change Ã¢Ë†â€™2.12 km [Ã¢Ë†â€™4.44,+1.10]. No fresh labels opened. Keep coupled reference and preserve S10 exclusions.
- [x] S13a Predeclare event-separated validation on the same development population. Treat both 2009 parents as one event. Check chronology from actual fit target epochs, use earlier Fengyun training to forecast 2009, label reverse-time tests retrospective only. Compare joint and single-head learning at matched budgets, fit normalization in each fold, preserve all failed fits and coverage. Check sensitivity to dominant fragments, phase fallbacks and seed variability. Save model and optimizer states and receipts. Log exact commands before execution.
- [x] S13b Predeclare longer-horizon training and ablations if justified. Preserve fresh fragments until a frozen rule passes. S05 real breakup validation, S06 uncertainty and E06 physical identification remain open. No manual downloads required for S13a. No H, presentation, commit or push.

S13a1 + S13b1 protocols frozen together before fitting. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s13_train on S12 cached development prefixes. Fengyun only, 2009 held together, no reverse fold. Short and long Ãƒâ€” joint/state/area Ãƒâ€” seeds 12/13. Expect results/s13-v1/fit/{split.csv, chronology.json, inputs.json, per-run epoch checkpoints with optimizer and frozen choices, history.csv, complete.json}. No fresh labels.

S13a1/b1 chronology passed. 35 gradient contributors, 61 versus 90 labels, latest normalized origin 2007-10-02 and latest training target 2007-06-06 before 2009-03-03. S13a2/b2 run python -m research.s13_score after fit receipt, 105 development collision IDs only. Verify trained choices and S12 coupled agreement. Save results/s13-v1/score/{inputs.json, individual.csv, per-ID JSON, coverage.csv, complete.json}. No random sampling.

- S13a1/b1 all 12 fits and collision choices frozen before scoring.

S13a3/b3 run python -m research.s13_report after score receipt. Use only the sealed 105-ID panel with within-parent seed 1313 paired resampling and 97.5% intervals. Save report/{summary,paired,changes}.csv, decision.json, complete.json under results/s13-v1. Run python -m pytest -q tests and recheck all S13 receipt digests.

- S13a2/b2 25 collision checkpoints checked.

- S13a2/b2 50 collision checkpoints checked.

- S13a2/b2 75 collision checkpoints checked.

- S13a2/b2 100 collision checkpoints checked.

- S13a2/b2 replay and S12 comparison passed, 6300 scores.

- S13 decisions verified. Short False, long False.

S13a3/b3 complete. Both primary tests failed. 135 tests passed with one Astropy cache warning. S13c post hoc only. Run python -m research.s13_audit to check fit support, normalization isolation, sensitivity to retaining the coupled estimate after rejected fits, and short-joint crossed outputs for all held fallback IDs at all matched horizons. Use existing score and fit receipts, no retuning or fresh labels. Save results/s13-v1/audit/{support,crossed,sensitivity}.csv and receipts.

## S13 closeout

- [x] S13a/b/c complete. [Results](S13_RESULTS.md) and draft updated. 12 models, 72 epoch checkpoints, 6300 scores, 135 tests passed with one Astropy cache warning, 487 hashes verified. Neither planned contrast passed. Preserve S10 blocked IDs and all prior panels. Failure audit is post hoc.
- [x] S14a Predeclare training experiments on robustness to failed initialization and weak support. Compare a conservative no-correction fallback for unsupported fits against physically plausible training perturbations and separate state/area corrections. Keep chronological controls, report coverage, mean and extremes as well as medians. Require evidence on cases beyond the two observed regressions. No tuning on fresh panels. Save commands, checkpoints and decisions.
- [x] S14b Assess whether later-event validation is justified under a frozen protocol. Keep E06 identification, real S05 verification and S06 uncertainty open. No downloads needed to begin. No H work, visuals, commits or pushes.

S14a1 predeclared S14_PROTOCOL.md. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s14_train on S12 prefix data, S13 chronological split, seeds 12/13, combined joint/state/area and drop-only/jitter-only joint, clean S13 weights as controls. Save results/s14-v1/fit/{inputs.json,history.csv,cycle.csv, per-arm epoch checkpoints with optimizer and receipts, complete.json}. No unused IDs.

S14a2 after fit completion run python -m research.s14_score on S13 collision prefixes only. Seal all native and stressed parameters before scoring, check clean S13 and coupled reproduction, include both joint seeds. Save results/s14-v1/score/{inputs.json,choices.json,locked.json, per-ID JSON, individual.csv,complete.json}. Reuse S13 target windows. No new selection.

- S14a1 ten fits sealed on the Fengyun training histories.

- S14a2 native and perturbed predictions frozen before scoring.

S14a3/b run python -m research.s14_report after score receipt. Use locked predictions and S13 coverage. Paired within-parent bootstrap seed 1414 and per-object sign averages. Save results/s14-v1/report/{summary,paired,changes,fallback}.csv, decision.json and complete.json. Run python -m pytest -q tests, verify receipts and decision. No later-event labels unless separately justified.

- S14a2 25 collision checkpoints checked.

- S14a2 50 collision checkpoints checked.

- S14a2 75 collision checkpoints checked.

- S14a2 100 collision checkpoints checked.

- S14a2 S13 controls replicated. 7326 scores sealed.

- S14 comparisons checked. Advance False.

S14a3/b primary failed (+0.576 km, paired 95% interval Ã¢Ë†â€™0.617 to +1.722 km), 7326 scores. 140 tests passed with one cache warning. S14c post hoc support audit python -m research.s14_support using S12 starts, S13 training split and sealed S14 scores. Compare osculating perigee, eccentricity and estimated exposure from energy prior against optimizer range. Save results/s14-v1/support/{objects,ranges}.csv and receipts. No model changes.

## S14 closeout

- [x] S14a/b/c complete. [S14 results](S14_RESULTS.md) and draft updated. 10 trained networks, 60 checkpoints, 7326 scores. 140 tests passed, one Astropy cache warning. 432 hash entries verified. Do not advance combined augmentation. Keep S13 guarded reference for development. No later-event labels opened.
- [x] S15a Audit available pre-2009 source histories for broader high-drag coverage before further model changes. Preserve S10 exclusions for validation, distinguish training-only expansion from unused targets, verify chronology and provenance. Predeclare a matched intervention on training coverage if suitable data exist. If coverage is inadequate, evaluate controlled synthetic high-drag histories with force mismatch and held regimes. No tuning on the two known phase failures. Log exact commands and checkpoints.
- [x] S15b Reassess evidence for later-event validation, E06 physical identification, S05 real breakup verification and S06 uncertainty. Keep H calibration and presentations deferred. No manual download needed for the local audit. No commits or pushes.

S15a1 local coverage audit. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s15_audit for all Fengyun IDs in data/clean/index.json, restrict to pre-2009 prefix endpoints and targets, check raw 2007/08 hashes and prior S10/S12 membership. No selection on forecast outcomes. Save results/s15-v1/audit/{coverage.csv,counts.json,inputs.json,complete.json}. No fresh collision labels.

2026-12-18 release checkpoint. S15a1 interrupted before implementation or execution. The preceding command is pending. Resume with the local coverage audit. Guide report and public release through S14 requested by user. Keep private draft, raw data and model caches local.
S15a1 corrected utc import before any receipt. Retry python -m research.s15_audit.
S15a1 CSV completed, counts JSON failed on numpy integer. Preserve interrupted source alongside partial outputs, cast counts to int and rerun python -m research.s15_audit into audit-v2. Check identical coverage.

- S15a1 verified 2007/08 hashes. {'total': 2147, 'prefix': 1657, 'eligible': 1393, 'below_300': 9, 'below_350': 22, 'below_400': 38, 'below_445': 84}

S15a1 complete. Identical coverage CSV hashes after retry. 22 low source candidates. S15a2 predeclared S15_PROTOCOL.md. Run python -m research.s15_data to lock pairs, record union exclusions, extract historical elements, fit and cache 44 training histories under results/s15-v1/data with receipts. Deterministic.

S15a3 after data receipts run python -m research.s15_train. Use paired low and matched source lists in fixed order plus S13 source histories. Reuse S13 training loop in isolated workers, seeds 12/13, joint short schedule 6 epochs. Cache additional weather in worker memory and save results/s15-v1/fit/{low,matched}/short-joint-{12,13} weights, choices, history, chronology and receipts.

- S15a2 verified 22 matched training pairs and union exclusions.

S15a2 complete. 7 phase rejections and 1 sparse among low additions, 1 phase, 1 sparse and 1 domain among matched. Both arms have 98 training targets. S15a4 after fit receipts run python -m research.s15_score using sealed choices, existing S13 development collision objects and horizon windows. Save results/s15-v1/score/{inputs.json,locked.json,choices.json, per-ID JSON, individual.csv,coverage.csv,complete.json}. Verify S13 physical and guarded controls.

- S15a3 four matched refits and all forecast choices sealed.

S15a3 complete. 24 optimizer checkpoints, 4 refits. Two failed targets per final epoch in each arm. S15b run python -m research.s15_report after scores, paired bootstrap seed 1515 plus final-checkpoint training exit replay using sealed parameters. Save results/s15-v1/report/{summary,paired,failures,changes}.csv and decision.json, complete.json. Run python -m pytest -q tests and check current receipts.

- S15a4 35/105 collision replays checked.

- S15a4 70/105 collision replays checked.

- S15a4 105/105 collision replays checked.

- S15a4 verified S13 controls and sealed 3780 scores.

- S15b matched comparison verified. Advance False.

## S15 closeout

- [x] S15a/b complete. [Results](S15_RESULTS.md) saved. Four joint refits, 24 optimizer checkpoints, 3780 scores and 2709 verified active hash entries. 144 tests passed with one Astropy cache warning. Use audit-v2, preserve interrupted audit. No fresh evaluation justified. Carry results/s15-v1/data/blocked.json forward including all 44 training additions. Use S13 guarded as development comparator.
- [x] S16a Separate source normalization from sampling with the two S15 pair lists, shared normalization ablations and paired training seeds. Predeclare endpoints and compare effective usable gradients and domain exits. Preserve failed cases, both parents and low-altitude subsets. Log commands and receipts before and after each run.
- [x] S16b Reassess longer-horizon robustness and evidence for event validation. E06, real S05 and S06 uncertainty remain open. No manual downloads for S16a. Keep S15 changes local unless asked to publish.

S16a1 predeclared S16_PROTOCOL.md. Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1'. Run python -m research.s16_train for LL, MM, LM, ML Ãƒâ€” seeds 12,13, identical S15 histories. Verify the original training lists, chronology and diagonal checkpoint reproduction. Save results/s16-v1/fit/{inputs.json,history.csv, per-cell epoch checkpoints, gradient traces, choices, complete.json}. No new IDs.

S16a2 run python -m research.s16_score after refit receipts. Reload weights, verify normalization, choices and S15 reference scores on the same 105 collision IDs. Freeze parameter ensembles before scoring, save results/s16-v1/score/{choices.json,locked.json,individual.csv,coverage.csv,per-ID JSON,complete.json}. No holdout expansion.

S16b after scores run python -m research.s16_report. Save results/s16-v1/report/{effects,summary,gradients,changes}.csv, decision.json and receipts. Within-parent seed 1616. Run python -m pytest -q tests and verify current hashes.

- S16a1 eight refits sealed, all 24 original epoch model states and histories reproduced.

- S16a2 35/105 new forecast checkpoints verified.

- S16a2 70/105 new forecast checkpoints verified.

S16b1 all 149 tests passed, one Astropy cache warning. Each run had 576/588 nonzero trajectory gradients. S16c post hoc numerical verification only. Run python -m research.s16_peaks to reconstruct the largest trajectory derivative in each run from the previous epoch and batch sequence, compare area component with centered differences at multiple scales. Save results/s16-v1/peaks/{verification.csv,complete.json}. No changes to training or criteria.

- S16a2 105/105 new forecast checkpoints verified.

- S16a2 reused 3780 identical S15 controls and scored 3024 crossed forecasts.

- S16b factorial comparisons and training traces verified. Advance False.

## S16 closeout

- [x] S16a/b/c [results](S16_RESULTS.md) saved. Eight runs, 48 optimizer checkpoints, 24 exact diagonal replicas. 3024 new forecasts and 3780 verified controls. Peak area derivatives independently checked. 149 tests passed, one Astropy warning and 453 current hash entries verified. LM failed. No fresh evaluation.
- [x] S17a Predeclare training-only influence diagnostics and matched refits comparing per-object gradient control with existing batch clipping. Hold normalization, samples and update budgets fixed. Verify changes on ordinary and high-sensitivity fragments, area saturation and domain failures. Keep S15 blocked IDs and do not tune on known failures. Log commands, decisions and checkpoints.
- [x] S17b Reassess evidence for later-event evaluation and remaining E06 identification, S05 real tracking and S06 uncertainty work. No downloads needed for S17a. No publishing without explicit instruction.

S17a1 predeclared S17_PROTOCOL.md. From Z:\Major with $env:PYTHONPATH='.deps'; $env:OMP_NUM_THREADS='1' run python -m research.s17_train. LL, MM controls and per-fragment LC, MC interventions, seeds 12 and 13 on S16 matched folds. Save results/s17-v1/fit/{inputs.json,history.csv, per-run epoch checkpoints and influence traces, choices, complete.json}. Reproduce all S16 diagonal checkpoints. No additional labels.

S17a2 after training verification run python -m research.s17_score. Freeze parameters for the S16 development panel and verify identical controls before reusing S15 baseline rows. Save results/s17-v1/score/{inputs.json,choices.json,locked.json, per-ID JSON, individual.csv, coverage.csv, complete.json}. No new object labels.
S17a1 initial worker stopped before any updates due to wrong module reference. Use direct s12_model import. Preserve interrupted source and input receipt. Retry python -m research.s17_train to fit-v2 with unchanged design before scoring.

S17b after forecast verification run python -m research.s17_report to compare guarded policies, stress groups and per-batch influence traces. Seed 1717 and 10000 within-parent draws. Save results/s17-v1/report/{summary,paired,changes,batches,influence}.csv, decision.json and receipts. Run python -m pytest -q tests and verify current hashes.

- S17a1 eight models frozen and 24 control checkpoint weights verified.

- S17a2 35/105 new forecast checkpoints verified.

- S17a2 70/105 new forecast checkpoints verified.

- S17a2 105/105 new forecast checkpoints verified.

- S17a2 reused 3780 identical S15 controls and scored 3024 gradient-controlled forecasts.

- S17b influence and forecast checks completed. Advance False.

S17b1 149+5 tests passed, one offline cache warning. Primary interval crosses zero. S17b2 post hoc python -m research.s17_sensitivity to quantify exploratory matched clipped vs S13 and seed variability at days 1/3/7/30. Same development sample only, S17 bootstrap seed 1717, no gate changes. Save results/s17-v1/sensitivity.

## S17 closeout

- [x] S17a/b [results](S17_RESULTS.md) saved. 8 training runs, 48 epoch checkpoints in fit-v2, 24 verified control replicas, 3024 new forecasts, 438 current hash entries verified. 154 tests passed with one cache warning. Primary failed. MC exploratory only. No new labels.
- [x] S18a Predeclare paired replication across additional seeds on matched and low source histories. Separate gradient direction from scale using a batch-norm-matched control. Keep comparator, chronology, training budget, S15 exclusions and penalty rules fixed. Quantify seed and object variability separately before considering fresh evaluation. Log exact commands and checkpoint state.
- [x] S18b Reassess whether neural development warrants further tuning or a frozen comparison. Real breakup validation still requires early tracking, E06 identification and S06 relative-state uncertainty remain open. No manual download for S18a. No publishing without explicit instruction.

## S18 replication
S18a1 Frozen [protocol](S18_PROTOCOL.md). Run python -m research.s18_train with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Resume from results/s18-v1/fit epoch receipts. Seeds 14 through 19. No fresh labels.

- S18a1 all 36 final models frozen.
S18a1 training sealed. S18a2 run python -m research.s18_score and resume from results/s18-v1/score after validating frozen choices.
S18a1 audit passed on 864 batches and 216 checkpoints. Training identities, target exclusion, chronology and first-batch norm checks passed. 162 tests passed with one offline cache warning.

- S18a2 35/105 guarded replays checked.

- S18a2 70/105 guarded replays checked.

- S18a2 105/105 guarded replays checked.

- S18a2 sealed 15876 guarded scores plus 756 reference scores.
S18b run python -m research.s18_report for paired bootstrap and seed variation on frozen predictions.

- S18b replication assessed. Advance False.

## S18 closeout

- [x] [S18 results](S18_RESULTS.md) saved. Verified 1,402 hash entries across fit, score and report. Six paired seeds gave five wins but the primary interval crossed zero and p90 exceeded S13. Keep S13 and coupled physics. No fresh evaluation or more clipping tuning.
- [x] S19a Predeclare an error audit on the existing 105 objects. Separate fallback and accepted starts, inspect along-track drift versus phase wrapping, target timing and physical-domain failures. Retain all penalties. Use prefix-only features for predictive diagnostics. Keep S15 exclusions and fresh events locked.
- [x] S19b Assess whether a physics or initial-state intervention is justified. E06 identification, S05 early tracking and S06 relative-state uncertainty remain open. No download needed for the audit. No publishing unless requested.

## S19 error audit
S19a [protocol](S19_PROTOCOL.md) frozen. Run python -m research.s19_replay with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Resume verified per-object records under results/s19-v1/replay. Keep the S18 panel locked.

- S19a 35/105 trajectories checked.

- S19a 70/105 trajectories checked.

- S19a 105/105 trajectories checked.

- S19a verified 378 S13 scores plus 420 diagnostics and 4034 phase samples.
S19b run python -m research.s19_report to verify the replay manifests and save summary tables.

- S19b paired contrasts, timing, geometry and prefix diagnostics sealed.

S19b2 Post hoc after observing three accepted extreme cases with all upper bounds active. Freeze a diagnostic on all 15 prefix fits at [3000 m,60 m,0.2] and all four fallback starts. At fixed S13 start, compare drag x0.5, x2 and solar pressure x2 against replay at day 30. No selection of a multiplier per object. Preserve 20000 km failures. Test 34444 domain crossing at both steps. Run python -m research.s19_stress. No promotion.

- S19b2 sealed 19 controls and 57 post hoc force perturbations.

## S19 closeout

- [x] [S19 results](S19_RESULTS.md) saved. 378 verified S13 scores, 420 component and step checks, 4,034 phase records, 19 force controls and 57 post hoc stress cases. Verified 615 hash entries. 173 tests passed, one Astropy cache warning. Primary interval includes zero. Keep guarded S13. No global force change.
- [x] S20a Freeze a historical validation experiment on existing prefixes to separate state shifts from effective drag. Check feasibility, support, identifiability and saturation on source histories first. Compare joint and state-only fits with a separately regularized drag multiplier at fixed solar pressure. Use only pre-origin information for decisions. Preserve the failure penalty, S15 exclusions and fresh-event lock.
- [x] S20b Assess tail safety, parameter recovery and whether further development is warranted. Keep E06 physical identification, S05 early tracking and S06 relative uncertainty open. No download needed for the local study. No publishing unless requested.

## S20 historical drag
S20a [protocol](S20_PROTOCOL.md) frozen. Use PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.s20_fit source then python -m research.s20_fit synthetic. Review source support and recovery before collision replays. Save results/s20-v1 per-object choices and receipts.

- S20 source locked 85 prefix decisions.

- S20 synthetic locked 36 prefix decisions.

- S20 source sealed 595 scores and verified 123 reference distances.
S20a source reviewed. 72/85 valid outer fits, 69 inner, 22 coupled bounds. Synthetic 33/36 valid, all three 350 km 4x cases rejected. S20b run python -m research.s20_fit collision and full, then python -m research.s20_score collision and full. Keep all penalties.

- S20 collision locked 105 prefix decisions.

- S20 full locked 105 prefix decisions.

- S20 collision sealed 735 scores and verified 315 reference distances.

- S20 full sealed 735 scores and verified 210 reference distances.
S20b 648 reference distances verified. Run python -m research.s20_report for the locked decision and diagnostics. 182 tests passed, one Astropy cache warning.

- S20b diagnostics sealed. Advance True.
S20b2 post hoc influence check after large 34612 gain. Run python -m research.s20_sensitivity. Verify full selection inputs match the earlier tail forecasts. Leave out each object in turn for diagnostics only. Preserve primary estimates and gate.

- S20b2 checked 202 inner scores, saved 525 leave-one-out contrasts.

## S20 closeout

- [x] [S20 results](S20_RESULTS.md) and exact reproduction sequence saved. 331 fit checkpoints, 295 score checkpoints, 2,065 real catalogue comparisons, 36 synthetic recovery cases. Verified 3,270 hash entries and 202 inner scores. Development gate passed vs coupled. Selected minus S13 day-30 interval crosses zero. Fengyun median regressed. Wide alone had lower collision medians than selected. No new labels or neural training.
- [x] S21a Freeze wide and selected as implemented. Stress-test drag recovery with independently perturbed density, solar pressure, cadence and endpoint noise. Quantify confounding, guard rejections and tail risk. Inspect 34105 and the unresolved S19 extremes. Preserve S15 exclusions. No downloads required for this local study.
- [x] S21b Decide whether to proceed to a frozen transfer comparison or integrate the wider physical initializer with the learned encoder. Retain S13 and coupled baselines. No fresh labels until protocol and leakage audit. E06, S05 early tracking and S06 relative-state uncertainty remain open. No publishing without explicit instruction.

## S21 robustness
S21a [protocol](S21_PROTOCOL.md) frozen. Run python -m research.s21_fit with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Lock 168 synthetic histories in results/s21-v1/fit before scoring. No new labels.

- S21a 168 cases locked, 126 distinct input settings. Verified 36 S20 controls.
S21a2 run python -m research.s21_score using locked estimates. Resume block checkpoints under results/s21-v1/score.

- S21a2 1008 outcome records sealed, including domain exits.
S21b resumed after interruption. All 12 score checkpoints present. Run python -m research.s21_report to verify inputs and compute the frozen decision.

- S21b stress criteria. Wide False, selected True.
S21b2 post hoc after a tied p90 on density reversion. Check common valid support for paired density histories and omit one orbit/drag block at a time. Run python -m research.s21_sensitivity. No changes to the frozen rule.

- S21b2 common-support and 12 omitted-block checks saved.

## S21 closeout

- [x] [S21 results](S21_RESULTS.md) saved. 168 cases, 36 verified controls, 1,008 outcome records, 355 hash entries checked. 189 tests passed with one offline Astropy cache warning. Selected passed, wide failed reverted-density p90. All methods missed 13 stressed reference exits. No new labels or training.
- [x] S22a Prepare a frozen transfer protocol for S20 selected versus coupled and guarded S13. Audit prior labels, event overlap, source chronology, S15 exclusion union and feature dependencies before opening any fresh outcomes. Distinguish unused fragments from independent events. Keep wide secondary. No manual download needed for local inventory.
- [x] S22b Assess eligibility and lock candidates and forecasts before scoring. Account separately for missing targets, domain exits, penalties and low-perigee support. Do not infer real reentry from catalogue absence. Defer neural integration pending transfer assessment. Keep E06, S05 early tracking and S06 uncertainty open. No publishing without explicit instruction.
S22a protocol frozen in S22_PROTOCOL.md. S25 is terminal. Audit and lock with python -m research.s22_lock under PYTHONPATH=.deps and OMP_NUM_THREADS=1.
S22a first lock failed serializing a NumPy count before saving IDs. Preserve lock/inputs.json, retry lock-v2 with same protocol and native integer.

- S22a locked 96 new model evaluation IDs from 358 eligible CZ-6A tracks.
S22b run python -m research.s22_fit to lock estimates. No low-perigee support among the 96 hash-selected fragments.

- S22b locked 96 sets of parameters. S13 replay verified on 41 source prefixes per seed.
S22b run python -m research.s22_forecast then python -m research.s22_report. No model changes after lock.

- S22b sealed 692 forecasts before reference position scoring.

- S22 scored locked replication. Improvement supported False. Close propagation study.

## S22 closeout | three milestones left

- [x] [Final propagation results](S22_RESULTS.md) saved. Verified 1,096 active hash entries and 195 tests with one offline cache warning. Sealed 692 forecasts across 96 previously unused model evaluation IDs. The primary interval crossed zero and mean worsened. Keep the result. Do not retune or reopen transfer. Preserve results/s22-v1/lock-v2/blocked.json.
- [x] S23 next. Follow the fixed checklist at the top. Finish the bounded breakup study, then S24 encounter uncertainty, then S25 final verification and written research record. See the updated completion plan for extension criteria. No manual download needed for the controlled studies.

## S23 reconstruction
S23a [protocol](S23_PROTOCOL.md) frozen. Updated roadmap with S25 as target and explicit extension criteria. Preserve S05 receipts and S22 exclusion lock. Run python -m research.s23_study with PYTHONPATH=.deps and OMP_NUM_THREADS=1.

S23a2 bounded solver improvement within S23. At least five late independent fits exhausted the original 60 evaluations. Preserve original code, receipts and results. Test a linearized three-component impulse initializer at the bracket midpoint (or fixed time) with nominal area, then same bounds, loss, observations, scaling and 60 nonlinear evaluations. Compare independent and common fits on all panels and robust versions on contaminated data. No truth input or per-case outcome selection. Prefer the revised common solver as a working default if failed fits decline across all stages and clean hourly common median and p90 are within 1% of original. Report regressions and computation including extra initial passes. Keep S24 and S25 as remaining milestones.

- S23a sealed 504 fragment estimates across nine paired release panels.

- S23a2 locked 288 revised fits with identical synthetic inputs.
S23b run python -m research.s23_report and python -m research.s23_compare. The initialized example reproduced the saved 23-hourly estimates exactly. Baseline suite passed 200 tests.

- S23b paired recovery and momentum audit. Prefer common on hourly data False.

- S23 solver comparison. Failures 80 to 24. Prefer initialized True.
S23b2 final bounded fix within S23. Revised ordinary fits all converged, direct robust loss still had 24/72 failed fits. Test an optional soft-L1 refit only after ordinary convergence at the common epoch, triggered by any absolute coordinate residual above 5 times the known 10 m noise scale. Keep the ordinary estimate on failure or no robust-cost decrease. No target input. Require better contaminated-track median and p90, unchanged clean and intact predictions and zero new failures for recommending the option. Evaluate all nine panels, then close S23. S24 and S25 remain.

- S23b2 outlier refinement evaluated. Recommend option on synthetic data True.

## S23 closeout | two planned milestones remain

- [x] [S23 results and runnable example](S23_RESULTS.md) saved. 504 original fits, 288 comparison fits and 108 outlier checks. Verified 331 receipt entries and 202 tests with one Astropy cache warning. Hourly common timing improved but p90 worsened. Ordinary initialization resolved late convergence failures. Direct robust fitting was unreliable. Optional refinement helped 8/9 affected tracks. No new labels.
- [x] Verified python -m research.breakup examples/release_observations.json --refine-outliers reproduces results/s23-v1/refinement/23-hourly.json exactly. Use research.breakup as the user entry point. Earlier solvers preserve the original experiments.
- [x] S24 next. Implement and test a controlled relative-state uncertainty calculation linked to S06, numerical checks and sensitivity. S25 remains the planned working handoff. No extension added. No manual downloads needed for the controlled setup. Keep S22 frozen and do not publish without authorization.

## S24 controlled uncertainty
S24a [protocol](S24_PROTOCOL.md) frozen. Compare a Gaussian encounter-plane approximation against nonlinear two-body sampling, including timing boundary and higher velocity uncertainty. Run python -m research.s24_study with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Keep S22 frozen. S25 remains the planned handoff.

- S24a sealed 19 scenarios. Baseline flags 0.
S24b bounded follow-up to the window-edge failure. Preserve primary results. Check the boundary using the half-disk plus half-ball identity for isotropic initial position uncertainty and deterministic straight-line relative motion. Compare with the existing finite-window result and matched linear simulations. Use the window-aware calculation for such cases. No new stage.

- S24b edge check. Half-line 0.296889, finite window 0.295303.

## S24 closeout | one planned milestone remains

- [x] [Controlled encounter results](S24_RESULTS.md) saved. 19 cases, 1,245,184 sampled pairs, 38 numerical checks, 76 verified receipt entries and 215 passing tests with one offline Astropy cache warning. Verified python -m research.encounter examples/encounter.json exactly reproduces the saved result. Boundary warning confirmed by the separate half-line check. No real covariance claims.
- [x] S25 working project and research handoff. Follow the checklist at the top. Verify a runnable local propagation example alongside research.breakup and research.encounter, dependency setup, tests, reproducible evidence, references and coherent paper and guide report. Address material gaps within S25 where feasible. Record any necessary scope changes with evidence and an updated endpoint. No new numbered stage planned. No publication without authorization.

## S25 completed work
- [x] S25a Literature and gap review. [Frozen protocol](S25_PROTOCOL.md) tests observation age and outlier weighting on S20 development IDs only. Run python -m research.s25_weighted then python -m research.s25_report. PYTHONPATH=.deps and OMP_NUM_THREADS=1. S22 remains sealed.
- [x] S25b Provide a standalone physical propagation example, check atmospheric sensitivity and verify all three example commands with the dependency set.
- [x] S25c Reconcile paper, report and guide, verify references and negative findings, run tests and hand off with limitations. No additional numbered task planned.

- S25a verified 85/295 controls and paired variants.

- S25a verified 190/295 controls and paired variants.

- S25a verified 295/295 controls and paired variants.

- S25a weighted comparison sealed. Change default False.
S25a decision recorded in results/s25-v1/report. All 295 controls reproduced. Combined weighting raised day-30 p90 from 3288.21 to 3447.33 km with unchanged median. Keep coupled. S22 excluded.
S25b verified standalone examples with .repro-g, PYTHONPATH cleared and only source and examples copied. pip check clean. See results/s25-v1/demo/isolated.json, breakup.json and encounter.json. S13 bundle replayed on 41 source prefixes. Daily correlation raised synthetic day-30 along SD from 10.70 to 17.65 km. Area bound flagged. No physical uncertainty calibration.

### S25c | Verified handoff

- [Final research review](S25_REVIEW.md) covers the literature, negative ablations, conditioning on matched objects and atmospheric assumptions. The post hoc audit found median day-30 discrepancy 30.53 km with zero saturated parameters (38 objects) and 961.53 km with three (27). Four fallbacks remain separate. Never use this audit as a validated selection rule.
- Working instructions in GETTING_STARTED.md. Local results/s25-v1 holds receipts, diagnostics.csv, report, isolated example outputs, tests.txt and the earlier guide and manuscript under archive. Standalone inference uses examples/s13_inference.json. Preserve the original optimizer checkpoints. The local PAPER_DRAFT.md and research run directories are ignored by Git. No commit or push.
- 220 tests passed. Astropy issued a cache permission warning during sandbox execution. The isolated Python 3.11 environment passed pip check and all three demos. python tools/check_s25.py verified key reported results and example outputs against the archive. Four PDF pages rendered and inspected. tools/render_s25.py uses ReportLab and Windows Arial for optional guide regeneration.
- No unfinished milestone. Further claims require independent evidence. Reopen only with a defined experiment, data, stopping condition and updated plan. Priorities if inputs become available are a truly unused event and independent orbit references, early tracks with parent information, and calibrated joint encounter covariance. No manual data downloads required for the three examples.

### GitHub handoff after S25

The user requested publication of the runnable project. Updated README and GETTING_STARTED for fresh clones. Included trained JSON inference weights, synthetic inputs, selected aggregate tables and reference outputs. Preserved the existing exclusions for the private paper, raw data, machine caches and training checkpoints. In the staged Windows Python 3.11 checkout an S09 geometry test initially required local weather. Replaced its input with fixed synthetic weather without changing assertions. Rerun passed all 220 tests with one Astropy cache warning. All three commands passed python tools/check_s25.py --run with PYTHONPATH cleared. The research roadmap remains complete.

## Independent completion audit | completed
Read-only evidence review at 6b7fa2d. No S26 or model selection authorized by this plan. Python 3.11, PYTHONPATH=.deps, OMP_NUM_THREADS=1. From root run python -m pytest -q tests and python tools/check_s25.py --run. Save tests.txt and demos.txt under results/audit-final-v1. Next inspect results/s25-v1/individual.csv full coupled only (2009, deterministic, no folds or seed), save audit script and output, review external methods and record bounded proposal. Keep S22 excluded.
- Verified Python 3.11.9 with .deps on the existing checkout. Both commands exited 0. 220 tests passed, one Astropy cache permission warning. All live examples verified. No fresh environment created for this audit.
- python -m research.audit_bounds produced results/audit-final-v1/bounds.txt. S25 complete receipt verified in rerun recheck.txt with identical output. 101 fits, four fallback. Within-parent correlations .767 and .858. Cosmos two vs three reverses. Exploratory only.
- python -m research.audit_timing produced results/audit-final-v1/timing.txt from data/raw/space-track/{satcat.csv,tle2008.txt.zip}. Deterministic, no folds or training. Cosmos 2421 metadata only, 458 timed prefixes and 267 possible day-30 matches. No evaluation access or model choices from these outcomes.
- [Audit and bounded proposal](FINAL_AUDIT.md) complete. Local links checked. No downloads needed yet. Next decision is the research question and case workflow. If accepted, start A with past exposure and membership reconciliation before any state scoring. Keep all 96 S22 IDs excluded. No UI, H work, training, commit or push.
## Accuracy priority | development comparison complete
User prioritizes actual prediction improvement. Defer paper, report, Git actions and UI. Keep Cosmos 2421 sealed for later qualification. Only S12/S15 Fengyun source (85) and S13 collision development (105), no S22. python -m research.accuracy_data then python -m research.accuracy_fit with PYTHONPATH=.deps OMP_NUM_THREADS=1. Write results/accuracy-v1. Match archived states at 7 and 30 days. Compare raw and median-B* SGP4, coupled ODE, guarded S13, neural phase residual dynamics with and without numerical dynamics input. Seeds 31,32,33, fixed 100 epochs. Primary day-30 paired median vs both SGP4 controls, require no worse p90 or mean and check day seven before promotion. No changes to default based on development scores. Keep failed numerical cases in metrics.
Accuracy v1 complete. 331 matches, 78 contributing source IDs, 135 labels. 223 tests passed. Command python -m research.accuracy_compare examples/orbit.json --experimental. No promotion. Hybrid median 95.68 vs SGP4 82.58 day 30. Neural without coupled 79.69 but 36/105 wins, worse p90. Day 7 ID 33788 rose 8.71 to 367.69 km with hybrid. One exploratory follow-up only, python -m research.accuracy_guard using same matched.json, fixed seeds and 100 epochs. Bound disagreement forcing at 0.01 rad at 30 days scaled quadratically with time for constant angular acceleration. Start at zero correction, allow signed adjustments, penalize positive log-error regressions relative to unmodified SGP4. Compare both arms and stop. No fresh validation.
Bounded follow-up finished. results/accuracy-v1/{fit,guard} hold configs, 25-epoch checkpoints, positions, individual and summary tables and complete.json. Guard changes multiple factors together. On matched development cases only, bounded neural phase correction without coupled input reached 5.382 km vs SGP4 5.628 day 7 and 76.612 vs 82.583 day 30. Paired parent-stratified bootstrap 95% interval on day-30 difference of pooled medians [-11.44,+11.29] km. Median paired change zero. Separate Cosmos 2251 medians 64.85 to 65.00 and Iridium 108.69 to 112.64. No robust advantage. Bounded hybrid including coupled reached 85.35 km. Keep negatives and all defaults. This is a horizon-conditioned neural ODE on angular residual only. It predicts positions, does not supply velocity or covariance, and depends on SGP4. Successful SGP4 endpoints condition this panel.
python -m research.accuracy_export verified receipts and replayed each of four ensembles on 196 rows. examples/phase_guard.json is the portable bounded bundle. python -m research.accuracy_compare examples/orbit.json --bounded passed, saved results/accuracy-v1/bounded.json. Original --experimental reads local first-pass weights. No further tuning on this comparison. Next accuracy question should address independent physical model error, with a synthetic recovery or source-only check before a fresh event. Cosmos 2421 timing only, untouched positions. Early real breakup observations and validated encounter covariances remain unresolved. No requests for manual downloads yet.
## Full physics-informed training | preparation
One command from Z:\Major with local dependencies, python -m research.full_train. Inventory and pilot first. Eligible population is the historical cleaned four-cloud archive with a 7–14 day prefix and at least one later match (1/3/7/30 days). Respect S22 lock-v2 blocked union except explicitly designated 85 source histories for training and 105 previously consumed development IDs for descriptive replay only. Reserve all eligible unblocked Cosmos 1408 for test (familiar event), 15% by stable hash within each earlier parent for validation, rest for training. No Cosmos 2421. Two seeds 41/42, batch 32, up to 12 epochs, early stop after 3 nonimproving validation epochs. Score matched methods on identical timestamps after freezing, retain failures at 20000 km. Primary test day 30 vs standard SGP4, paired object bootstrap, mean/p90 and failures alongside median. No training launch beyond a small separate pilot without user running the command.
Preflight passed. From Z:\Major in PowerShell set $env:PYTHONPATH='.deps' and $env:OMP_NUM_THREADS='1', then python -u -m research.full_train --workers 4. User requested to run long command themselves. Same command resumes from completed epoch and per-object caches. Do not launch twice or edit code during run. Inspect results/full-train-v1/complete.json, summary.csv, individual.csv, frozen.json and both seed histories before interpreting. Full run NOT started. No manual data required.
Inventory under results/full-preflight-v1. TLE and historical weather coverage verified for all 3957 included IDs (79926 prefix TLEs). 2068 training IDs / 6710 labels across day 1/3/7/30, 350 validation, 1434 later test and 105 descriptive replay. 900 excluded, 718 insufficient histories, 321 no target. One first prefix per object. Earlier projects examined Cosmos 1408 so the test is model-specific. 2009 replay shares event with some new training objects. All 96 S22 exclusions untouched.
python -u -m research.full_train --pilot completed in 59 seconds on 12 training IDs only. Resume matched both frozen models. Checked numerical loss gradient on a 4-horizon training history against centered differences, scaled relative norm discrepancy 1.97e-5. python -m pytest -q tests passed 227 with one cache warning. No full-run performance claim. Defer later science questions, paper, Git and UI.
## Accelerator benchmark | in progress
No full training or test access. Compare 32-job training batches from pilot training-only records, unchanged 60 s FP64 RK4 and all forces. Check domain exits, positions, Jacobians, objective and parameter gradients including correction perturbations. Require identical failure masks, at most 1 metre position difference, relative scaled Jacobian and gradient discrepancies below 0.001 and absolute log loss difference below 0.001. Prefer CPU if slower or outside tolerances. Keep dependencies in .gpu. python -m research.benchmark_device, results/device-v1.
## Full training completed and verified
User ran python -u -m research.full_train --workers 4 --device cpu. results/full-train-v1/complete.json matched all 35 hashes. Both seeds selected epoch 12. Unique split IDs with zero S22 overlap. Cosmos 1408 test consumed, no tuning. At 30 days on 1244 matches pooled median km full 6035.41, S13 5299.96, coupled 4405.37, selector 4323.82, SGP4 4904.44. Full minus SGP4 paired 95% interval +682.12 to +1656.95 km. On 1212 full completions full 5952.29 vs SGP4 4831.12. Descriptive 2009 replay full 136.84 vs SGP4 82.58. No promotion. Archived states-30.csv matched training perigee below 445 km 118/1837 vs test 791/1244. Investigate low-altitude generalization with training-only diagnostics before any retraining. Preserve Cosmos 2421 and all existing exclusions.

## Accuracy investigation after full training
Development only. Use full-train-v1 train and validation, never Cosmos 1408, S22, replay or Cosmos 2421. python -m research.force_probe then python -m research.phase_windows and python -m research.phase_study with PYTHONPATH=.deps OMP_NUM_THREADS=1. results/phase-study-v1. Compare frozen full model, coupled, half/double drag and signed RTN on validation. Compare first vs rolling training origins and altitude weighting for a bounded residual angular ODE anchored to SGP4. Development criterion lower median at both 7/30 days, inspect paired intervals, tails and parent consistency. No promotion on this evidence.

Development results in results/phase-study-v1. Completed force probe and 15 fits. Rolling median improved on all three parents, but 30d tail worsened and 34306 regressed >1100 km. One post hoc cap check only, use existing bounded experiment 0.01 rad at 30 days with quadratic scaling, smooth tanh, rolling ensemble. python -m research.phase_compare --audit then python -m research.phase_compare examples/orbit.json. No model selection on held-out data. python -m research.phase_inventory completed two-year availability scan for possible extra training IDs.

## Phase study complete | development only
Archive results/phase-study-v1. No new test outcomes. Commands above ran with .deps. 350 validation objects, 264 day-7, 305 day-30. Frozen full versus coupled 30d medians 94.51 vs 152.32 km. Coupled drag x0.5 and x2 without refitting 182.62 and 287.50. Median absolute along-track 92.02 km for full. SGP4 baseline reproduced archived validation distances within 0.009 m.
Analytic reduced neural ODE on top of SGP4. 10449 day-7 and 11531 day-30 train targets including later windows, one unusable SGP4 training anchor. Training dates overlap validation periods, split by object only. 5 arms x 3 seeds 51-53, fixed 60 epochs. Rolling pooled day-7/30 median 4.937/56.095 vs SGP4 5.553/69.329. Day-30 mean 467.41 vs 455.23 and p90 745.76 vs 698.55. Stratified object intervals exploratory, unadjusted. Cap check post hoc median 59.49 mean 452.11 p90 713.25. Retain both as experimental, no promotion. Replayed rolling shifts on 569 rows, ran demo with examples/phase_rolling.json. Full research evidence retained. No retuning on the consumed tests.
Next bounded work before a long run is to qualify low-altitude sources in availability.json with provenance, overlap, checksums, weather and timing checks. Counts from raw year windows only, not qualified. Evaluate a development objective penalizing tail regressions on train-only folds. Preserve Cosmos 2421. No manual download needed yet.

## Independent and hybrid accuracy experiment
PYTHONPATH=.deps OMP_NUM_THREADS=1. python -m research.free_orbit builds training/validation numerical states from full-train-v1. python -m research.tail_fit fits residual ODE on our own propagated trajectory and a separate capped SGP4 residual with regret penalty. 51/52/53, same train/validation split, 7/30 days. results/orbit-study-v1. Check local extra data checksum, duplicates, overlap and coverage. Freeze candidates before retrospective Cosmos 2421 score. Report day 30 primary paired median vs SGP4, failures, mean and p90, day seven secondary. No promotion if tails worsen. Keep S22 and Cosmos 1408 closed.
## Orbit study completed checks
The full-train-v1 run is complete. Local experiment only. No deployment change. Commands below run from Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1.
* research.tail_fit used all 3401 valid 7/30-day numerical training endpoints and 21979 rolling hybrid endpoints. Three seeds per arm. Validation median km day 7 / 30 for original independent phase ODE 12.25 / 91.77, coupled 20.46 / 152.32, prior full neural 13.33 / 94.51, capped hybrid 5.51 / 62.31, SGP4 5.55 / 69.33. Hybrid 30d mean and p90 450.60 and 687.95 vs SGP4 455.23 and 698.55, exploratory bootstrap difference includes zero.
* python -m research.orbit_coverage. Use coverage-v2.json (corrected two-digit 08 year). USA 193 21 and BREEZE-M 13 day-30 matches. Many 2019 lines without checksums excluded. No extra downloads for the next fit.
* python -m research.orbit_transfer then python -m research.orbit_score. Frozen Cosmos 2421 retrospective transfer now consumed. 350 day 7, 267 day 30. Predictions stored before labels. TLE-derived observations and references, same parent, multiple episodes, no claim of tracking truth or prospective validation. Day 30 independent 4231.75 km vs SGP4 5508.62 and coupled 4153.43. 160 wins vs SGP4, object bootstrap median difference interval [-1957,-466] km, 8 domain failures penalized at 20000 km. Hybrid 5448.78 km. Day 7 own median 401.28 vs SGP4 424.96 but p90 4002.82 vs 2334.91. No promotion or tuning on this event.
* python -m research.orbit_gravity then python -m research.zonal_fit --workers 2. Development only with J2 historical fit unchanged and J3,J4 added in forward rollouts. Frozen independent head 12.16 / 88.74 km validation, 30d p90 1453.26. Untested on new events. python -m research.own_forecast results/orbit-study-v1/example_history.json --model zonal runs the independent path. Original CLI replay matched the first validation object's cached errors on both horizons at matched epochs.
* User-run next experiment is python -u -m research.zonal_fit --workers 4 --train to rebuild training forecasts and retrain only the independent residual on the upgraded physics. Compare results/orbit-study-v1/zonal/refit.csv against frozen.csv, fits/validation.csv and previous models. No test scoring. Use --model refit after training. Future priorities are consistent backward fitting with upgraded gravity, more low-perigee training arcs and independent precise tracking for external validation.

## Zonal refit completed by user
Verified three saved models and identical validation keys. Refit vs frozen 7d median 11.64 vs 12.16 km (153 better, 110 worse, one shared failure). 30d 96.87 vs 88.74 (129 better, 175 worse, one shared failure), mean 784.55 vs 773.55 and p90 1435.55 vs 1453.26. All three cloud medians worse at 30d. Paired object bootstrap stratified by cloud, 10k draws seed 3133, median difference intervals [-2.44,1.78] and [-10.04,17.99] km. Keep frozen zonal as independent development reference. No test use. Prioritize a consistent backward J3/J4 fit before more training.
## Independent arc dynamics | development only
Ran research.arc_motion, research.arc_fit, research.arc_robust, research.arc_axis and research.arc_check with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Results in results/arc-motion-v1. No closed events accessed. Preserve these development scores. No production/default or publication change.
* Same J2/J3/J4 and Sun/Moon point masses in both directions. Zero area gravitational trajectory, effective drag learned through along-track curvature and jerk (no explicit solar pressure or density fit). Phase history estimates initial drift. No future SGP4, B-star or future weather inputs. Historical states and labels still derived from TLEs. Independent 7/30d uncorrected quadratic medians 6.20/75.27 km vs linear 17.78/268.66.
* Three seeds 51/52/53 per neural fit. First window 5.89/61.75, triple 30-day loss weight 6.11/60.68, rolling 6.09/62.96, low-perigee weighting 6.08/62.28 km. Additional training-only origin near +45 days. Weighting alone did not resolve large errors. Screen inconsistent older arcs using prefix only. Extend zero-area propagation to 4000 km upper bound. 6693 valid train endpoints across two windows, 569 validation endpoints. Robust rolling 5.99/62.85 vs long-weighted rolling 6.01/62.93. Reused robust rolling weights with pole fixed at forecast epoch for the new aligned inference experiment.
* python -m research.arc_forecast results/orbit-study-v1/example_history.json uses aligned mode. 7/30d validation medians 5.267/62.349 vs SGP4 5.553/69.329. Means 35.25/484.56 vs 29.59/455.23. P90 46.14/695.93 vs 57.11/698.55. Zero failures. 145/264 and 165/305 wins. Object bootstrap median difference intervals [-2.22,0.61] and [-17.75,5.00] km. Aligned replay verified at matched epochs on 29728,30240,31492. Development comparisons only. Preserve other event holdouts for future independently frozen tests. Additional independent tracking data is needed to claim physical accuracy. Training and validation dates overlap.

## Aligned training and independent references | after Git checkpoint cc9444b
Local work only. PYTHONPATH=.deps, OMP_NUM_THREADS=1. Run modules with python -m research.<module>. aligned_data regenerated 6695 targets including later train-only arcs. aligned_fit trained aligned, drag transient, and tail-sensitive dynamics (3 seeds each, 6693 usable including 405 low). Selection by equally weighted relative validation median, mean and p90 across both horizons vs old model. Tail selected at 0.99494. Its 7/30d medians 5.46/64.84 km vs old 5.27/62.35, SGP4 5.55/69.33. Means 33.49/481.73 vs old 35.25/484.56 and SGP4 29.59/455.23. Low perigee (<445 km) medians 74.64/1496.98 vs SGP4 80.41/2426.66 (14/15 rows). Effective learned drag, no measured density or individual ballistic coefficient identification.
* aligned_holdout, aligned_issue, score_fresh. Results in results/aligned-v2. Frozen before outcome comparison. All three populations consumed. H-2A 2018-084 in 2021, 29/26 available, median 88.09/1296.86 vs SGP4 60.94/3425.78 km. 7/29 and 18/26 wins. Cosmos 1818 coolant 2 per horizon. Ariane 1992-072 incorrectly admitted by perigee alone. All 8/13 forecasts failed the upper bound with 20000 km penalty retained. For new runs use leo_forecast to check both apsides. No reranking on external labels. Do not rerun the old freeze after adding more source files or precise data, use saved predictions.
* Precise reference files from https://s1-orbits.s3.us-west-2.amazonaws.com/AUX_POEORB/ plus each local basename in data/raw/sentinel-precise. Source hashes in freeze.json and monthly-inputs.json. Earth-fixed nominal position and velocity samples interpolated via cubic Hermite to UTC target and transformed to GCRS. Sentinel-1A first paired check at Feb 1 and 24 2023 lost both 20.35/165.09 vs 19.82/145.54. Separate precise_monthly follow-up, 15th March-November 2023, May 7d unmatched. 6/8 and 6/9 wins, 9.62/32.05 vs 17.25/116.03 km. Repeated active satellite, no independent debris tracking truth. TLE-derived histories. Use new events for future confirmation.
* python -m research.leo_forecast results/orbit-study-v1/example_history.json uses the local candidate. 10 targeted pytest checks passed. No promotion. Maintain prior and new models separately.
## Whole-event and solar transfer experiments | local only, no default change
Run from project root with PYTHONPATH=.deps OMP_NUM_THREADS=1. Evidence in results/transfer-v3. Modules in sequence: transfer_inventory, transfer_geometry, transfer_fit, transfer_issue, score_transfer_v3, transfer_replay. Original 6693 train targets plus two event exclusion runs (Fengyun vs entire Iridium and Cosmos collision). Validation medians km for held-event models 5.65/66.13 vs SGP4 5.55/69.33. Retrospective development diagnostics only. Daily zonal MSIS 2.0 profiles with past-only drivers, integrated curvature fit and effective Cd A/m proxy. This is a fitted drag proxy, not independent physical identification. No SGP4 forecasts or B-star as neural inputs. TLE-derived Cartesian histories.
* 2023 first eligible 12-14d window per object in 16 held-out launch groups. 87/104 matches. New median 45.71/279.25 km vs SGP4 25.97/273.64. Historical error files under transfer-v3 from transfer_issue and transfer_slr have invalid previous tail column because two features were suppressed. DO NOT use those tail columns. Use tail-corrected.json (transfer_replay), exact original validation replay verified. Corrected previous 49.79/338.75. New model wins 64/87 and 66/104 vs previous. New and SGP4 numbers unchanged. Keep frozen inputs unchanged.
* transfer_solar, solar_features, confirm_parents, solar_train expanded to 9335 targets with 2642 training targets from original train objects in 2022. Added November validation (391 endpoints) distinct objects. Confirmation 2024 parent groups separate from 2023. 103/131 endpoints. Expanded median 6.685/78.752 km vs SGP4 2.285/40.257. 30d mean 654 vs 795 km. Wins 10/103 and 58/131. No operational promotion. Most issue times clustered in January. Unseen launch groups are not all verified single breakup events. Both annual panels consumed. Five worst cases caused 81% of 2024 seven-day total error. Uncorrected quadratic phase baseline overshot on 178/184 November 2022 seven-day cases. Future work should separate weather regimes and multiple issue dates before any fresh assessment. Experimental forecast with python -m research.solar_forecast results/orbit-study-v1/example_history.json.
* Downloaded ESA Origin from https://zenodo.org/records/4986292/files/space-debris-the-origin.zip (MD5 bacb7cda14f58c7524e329fb9100ee6c). Minimum semimajor axis 39048 km, excluded. EDC anonymous ftp under edc.dgfi.tum.de/pub/slr/data/npt_crd/envisat/2021/ months 01 03 07 08 12. Coordinates from pub/slr/products/pos+eop/weekly/2021/211225/ilrsa.pos+eop.211225.v70.snx.gz. ILRS data, acknowledge ILRS information resources. File hashes in edc-files.json. Run envisat_extract then transfer_slr, slr_geometry_check, solar_slr. Central normal point from each matched pass, two-way flight time, station coordinates transformed at transmission and reception, approximate geometric range only. 14 matches per horizon. Three KUN2 passes give below-horizon geometry around -50 degrees using nearest catalogue states. Keep all measurements. Sensitivity excluding them 11 per horizon median absolute range error expanded 0.355/1.718 km vs SGP4 0.146/2.301. All-pass medians 0.625/3.336 vs 0.157/2.772 km. Repeated inactive satellite, not individual fragments. 12 targeted tests passed including forecast replay. No Git or paper changes.

## Continuous drag and 2025 transfer | local experiment
From Z:\Major set PYTHONPATH=.deps and OMP_NUM_THREADS=1. python -m research.dynamic_data 2024 and 2025 use original disjoint development objects and separate parent launches. Then dynamic_history, dynamic_fit, dynamic_gravity, dynamic_ablation, dynamic_forecast --issue, score_dynamic, compare_dynamic. All outputs in results/dynamic-v1. Replay a new history with python -m research.dynamic_forecast results/orbit-study-v1/example_history.json. Input consists of 7-14 days of GCRS Cartesian observations in SI units, local historical weather required. 15 tests passed. No Git action.
* 11,498 training endpoints (6693 original, 2642 in 2022, 2163 in 2024), 3 seeds. Training F10.7 now reaches 336. Robust multi-epoch phase intercept, drift, curvature, MSIS 2.0 density, inferred effective Cd A/m with decaying log-rate terms. Quadrature of continuous along-track acceleration on top of a separate gravity trajectory. No full Cartesian drag coupling or uniquely measured coefficient. 12 vs 32 integration nodes differed by at most 0.0000091 km on the new panel.
* EGM96 from https://icgem.gfz.de/getmodel/gfc/971b0a3b49a497910aad23cd85e066d4cd9af0aeafe7ce6301a696bed8570be3/EGM96.gfc SHA256 5247A9E9C316DD2C8F8FD491D53BE0E163CB5CB3676B021754240CC9E44CB43B. Added only zonal degrees 5-8 to J2-J4 in history and forecast during inference. In 2024 validation, J5-J8 lowered medians from 18.59/272.37 to 18.36/270.41. Separate MSISE-00 ablation 18.01/277.85. Kept MSIS 2.0 and froze higher zonals before external scoring.
* Consumed 2025 panel. 129 objects, 32 previously unused parent launches (not necessarily distinct breakup events), 100/120 matched forecasts at 7/30 days. No failures. Medians 6.632/105.185 km vs 9.054/121.652 previous solar model and 4.209/100.249 SGP4. Wins vs SGP4 38/100 and 46/120. Parent cluster bootstrap differences [0.13,5.54] and [-40.69,45.80]. 90th percentiles improved but means worse. Largest five account for 65/56 percent of total error. Only 3 examples below 445 km per horizon. Do not tune or claim consistent superiority. No default promotion.
* Prior Envisat replay on 14 passes per horizon. Median absolute range errors 0.249/2.509 km vs SGP4 0.157/2.772. Without 3 below-horizon records, 0.215/1.439 vs 0.146/2.301. Repeated inactive spacecraft observations, not independent fragment positions. Next priority is high-altitude initial motion error and better coverage of low-perigee fragment tracking.

## Cartesian drag and energy reconstruction | local development
Results in results/cartesian-v1. PYTHONPATH=.deps and OMP_NUM_THREADS=1. No default change or publication. Modules in order cartesian_diagnose, cartesian_inventory 2025 2023 2021, cartesian_prepare, cartesian_fit, cartesian_ode, cartesian_forecast --issue, score_cartesian. Inventory preserves prior ID and launch exclusions via members.json. Use saved membership. Parent launches are not necessarily individual collision events. Earlier years are retrospective. Test labels consumed. No tuning on these outcomes.
* Previous high perigee 7d median absolute radial/along/normal errors 0.611/3.446/0.117 vs SGP4 0.243/1.760/0.247 km. Three of the five largest 7d errors involved launch 2010-027. Added weighted short and long history reconstruction and 301 development endpoints for 11799 total. Primary phase candidate vs diagnostic Cartesian trials. Three-dimensional Cartesian integration uses neural Cd A/m and density response from the trained phase model transferred to rotating-atmosphere drag. No end-to-end Cartesian retraining. Fixed-step DOP853, J2-J8 and Sun/Moon. Density stress is a sensitivity, not a calibrated interval.
* 485 forecasts from 298 IDs. Perigee <445 km includes 211 IDs and 199/133 matched 7/30d endpoints. Medians candidate 161.23/2649.63 km vs previous 342.96/2601.05 vs SGP4 257.16/3385.94. First new panel >700 km worse than SGP4 4.48/40.45 vs 1.56/22.48. Cartesian-only 5 and 7 domain failures retained at 20000 km. Keep research.cartesian_forecast experimental.
* Separate high-altitude development and confirmation via high_inventory, high_energy, high_fit, high_score. Velocity-history energy change and curvature estimates, 9097 training targets above 650 km, test >700. 87 other objects from 58 separate launches in 2025. 69/83 matches. Energy 3.005/34.023 km vs previous 3.617/55.197 and SGP4 2.296/40.266. Wins 35/69 and 44/83 vs SGP4. Parent bootstrap intervals cross zero. Independent command python -m research.high_forecast path-to-history.json. Both new commands use sorted GCRS arrays of Unix seconds and SI position and velocity. No combined model evaluated.
* Independent range checks via ande_extract and ande_check. Downloaded EDC legacy data under ftp://edc.dgfi.tum.de/pub/slr/data/npt/andep/2009/andep.200911 and corresponding andec plus products/pos+eop/weekly/2009/091121/ilrsa.pos+eop.091121.v25.snx.gz. Acknowledge ILRS/EDC. Matched 42/43 passes, one central point per target per day with station coordinates. Approximate geometric slant range ignores metre-scale corrections. ANDE spheres at 310–325 km are research satellites, not collision fragments. Candidate 42.41/764.12 km, Cartesian 29.43/1294.08, SGP4 34.04/674.90. 18 targeted tests passed including independent high and low replay. Additional testing needs separate launch groups and direct fragment measurements.
## Direct Cartesian training cycle
- [ ] Reconstruct initial phase rate with energy history, train through numerical XYZ rollouts and benchmark cost.
- [ ] Reserve separate launch groups, expand low-altitude coverage, compare uncertainty and extreme misses.
- [ ] Check independent low-altitude ranging and verify saved forecasts. Keep Git untouched.

## Direct Cartesian cycle results
- [x] research.xyz_train trained a 320-target residual head on full Cartesian endpoint loss via central differences for speed and drag through DOP853. Pretrained dynamics frozen. 39.9 seconds including startup. research.xyz_predict blends phase and energy model shifts at 650-700 km and separately returns the direct XYZ pilot. No default change.
- [x] research.xyz_inventory 2024 2022 and xyz_predict --issue, xyz_score. 177 objects, 88 launch groups disjoint from prior launch screens. 2022 and 2024 retrospective, shared weather with development years. 169/122 forecasts. Unified 7/30 median km 241.72/1433.33 vs SGP4 186.80/1603.32. Wins 79 and 75. Overall launch intervals cross zero. Above 700 km 2.03/54.53 vs 2.71/279.43 only 9/10 cases. Below 445 km 96/49 cases. Unified no failures, direct 6/5 vs prior Cartesian 12/10 with 20000 km penalty. This panel is consumed. Extreme errors concentrated around low perigee. Do not tune on it.
- [x] xyz_laser October 2009 ANDE via EDC legacy andec.200910 and andep.200910. Same orbit history sources and two spheres as earlier, 54 matched range cases per horizon. Unified 28.25/282.65 vs SGP4 14.77/310.74 km. xyz_weather recorded future drivers are diagnostic only. xyz_drivers pre-2006 ridge forecast mixed results, not adopted. 21 targeted tests including replay and derivative passed.
- [x] User-run python -u -m research.xyz_full --workers 4 from Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1. 11870 training rows including 71 additional targets. 729 object-separated validation endpoints, 2022 and 2024. Automatic resume every 256 targets, one pass. Smoke run trained 32, validated 16 and replayed checkpoint successfully. Inspect results/xyz-v1/direct-full/validation.json before deciding on further changes. No Git action.

## Full XYZ audit
- [x] research.xyz_audit verified source hashes, checkpoint and exported weights, replayed 729 validation predictions on 220 objects. research.xyz_replay_full rescored the previously opened 177-object panel. research.xyz_compare computes paired intervals and joins earlier dynamics by year, object and horizon. See results/xyz-v1/audit-full. Subgroup rows in comparison.txt are below 445, 445 to under 700, 700+ km, 2022, 2024. Columns are count then median km for direct, pilot, unified and SGP4.
- [x] Validation median km 10.99/191.10 vs pilot 10.58/183.36 and SGP4 7.25/151.83. Direct wins 108/347 and 156/382 vs SGP4. Drag alone 10.78/188.11. Prediction path with full weights 11.08/190.07. Defaults unchanged.
- [x] Retrospective external median 239.28/1240.73 vs SGP4 186.80/1603.32. Launch intervals span zero. Direct failed 8/6 times at 209-288 km perigee. Validation has 0/1 cases below 445 km. Retire this external panel for confirmation.
- [ ] Build separate low-perigee development sample. Diagnose solver exits against observed survival and test shorter integration steps. Replace flat failed-rollout penalty in training with sensitivity to minimum altitude when observations confirm survival. Retain failure penalties for scoring.
- [ ] Align training and inference history reconstruction. Test drag-only versus regularized velocity from multi-epoch energy, with short-horizon along-track supervision. Require matched comparisons to pilot, dynamic and SGP4 before a new long run. Reserve fresh launch groups.

## Energy v2 | independent orbit-averaged Neural ODE
- [x] Historical low-perigee extension from local Space-Track archives 2007-2010 and 2018-2019. Use saved membership. No shared launch between the new external panel and development. Counts refer to matched endpoints, including repeated objects. Earlier modern validation remains object-separated. Training 12579, validation 1050. Reconstructed perigee below 445 km for 848 training and 65 validation cases.
- [x] New GFZ data at https://kp.gfz.de/app/files/Kp_ap_Ap_SN_F107_since_1932.txt saved as data/raw/gfz-energy-v2.txt (SHA256 d056c3f93fae008c81acbbb9db803e55044a7280e2fdd2cc3922e04a6744d98b). Geomagnetic Observatory Niemegk, GFZ Helmholtz Centre for Geosciences. Matzka et al. 2021 https://doi.org/10.1029/2020SW002641. Used prior-day F10.7 and three-hourly ap, filling missing measurements from earlier days only.
- [x] Shared J2-J8 gravity reconstruction, three energy-history time scales, bounded phase-rate correction, joint differentiable orbit-averaged drag fit. Four variants with seeds 71, 72 and 73, 36 epochs. Energy selected among new models. Additional 27-day atmospheric modulation and explicit energy anchoring did worse on combined validation. Old phase still better on aggregate validation. Do not replace default.
- [x] Local run order with PYTHONPATH=.deps and OMP_NUM_THREADS=1 is python -m research.energy_inventory then energy_prepare, energy_panel, energy_fit, energy_score and energy_laser. Requires earlier experiment caches, local gravity coefficients, MSIS weather and tracking archives. Results in results/energy-v2. Standalone local example with exported weights via python -m research.energy_forecast results/orbit-study-v1/example_history.json. No SGP4 trajectory or B-star used at inference. TLE conversions still used to generate study histories and reference positions.
- [x] Sealed retrospective panel consumed. 113 objects, 42 launch groups, 228/264 forecasts at 7/30 days. Median km energy 1.657/15.387, direct-full 1.663/14.881, phase 1.666/15.526, unified 1.837/15.718, SGP4 1.433/12.056. No failures. Wins 125/228 and 121/264, launch medians 16/36 and 15/41. Launch bootstrap 95% intervals for median differences [-0.297,0.696] and [-1.920,7.808] km. Launch groups do not establish distinct collision events. ANDE laser range medians 27.95/305.20 vs SGP4 14.77/310.74 km, 54 repeated passes per horizon on two research satellites. 248 tests passed.
- [x] Earlier 14 Cartesian domain exits persist at all three step sizes via research.xyz_steps. Orbit-averaged forecasts cannot validate survival. The 15/17 low-perigee cases contribute 94.6/73.4 percent of summed error on this fresh panel.
- [ ] Prioritize low-perigee survival and time-dependent drag with independent early fragment observations. Compare historical energy bias and along-track timing above 700 km on development only. Reserve new events for any further evaluation.

## Low-altitude decay and collision tests | decay-v1
- [x] Local modules in order with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.decay_inventory then decay_fit, decay_gravity, decay_check, decay_events, decay_early and decay_laser. Example command python -m research.decay_forecast results/orbit-study-v1/example_history.json. Local weights and records in results/decay-v1. No Git or default changes. 251 tests passed including exclusion and prediction replay.
- [x] Held out both sides of the 2009 collision jointly, plus two separate deliberate collisions by exact launch and fragment name. No training or validation ID overlap with test. Historical event references are NASA https://ntrs.nasa.gov/api/citations/20090017680/downloads/20090017680.pdf and https://ntrs.nasa.gov/api/citations/20220019160/downloads/HOOSF_16e_all_for_STRIVES.pdf (USA 193 and Microsat-R). Previous project work has used some of these populations. This is retrospective event exclusion for the new weights. Iridium 33 and Cosmos 2251 test histories are from 2022/2024, not the original breakup week.
- [x] Refit control from scratch on 8923 endpoints. Three specialists trained on perigees below 650 km with greater weight below 445 km. Seeds 71/72/73. 833 validation endpoints including 34/31 below 445 km. Validation chose constant effective area plus changing density, with continuous blending to the control by 600 km. Integrated exponential decay feedback lowered validation medians but worsened large misses. Periodic effective area did not win. Area and attitude are unobserved. The reduced ODE predicts along-track shifts, with bounded feedback, no reentry time or survival prediction. Matched samples require later catalogue observations.
- [x] J8 vs J16 on 374 high-perigee Fengyun validation forecasts, matching history and propagation degrees with weights fixed. Medians 10.162 to 10.154 km and 126.343 to 126.329 km. Retained J8.
- [x] Sealed results in errors.csv. Combined low-perigee forecasts from USA 193 and Microsat-R, median km at 7/30 days 1563.52/9473.64 vs control 1725.07/9168.97 vs SGP4 1644.43/8889.92. Wins 85/151 and 54/97. Ten SGP4 30-day failures penalized at 20000 km. On 87 shared successes 44 wins, median 9296.70 vs 8172.07 km. Seven-day mean worse. Median wins only on Microsat-R at seven days and Iridium/Cosmos at thirty days across six comparisons. No consistent superiority. No selection on these outcomes.
- [x] Exploratory early-errors.csv from frozen weights on 1/3 day matches, no week-long future tracking required. Low-altitude median 96.18/285.18 km vs SGP4 23.61/237.66. Training only used 7/30 day endpoints. Separate training data needed to investigate initial phase, velocity and near-term drag.
- [x] Additional public ILRS/EDC observations from ftp://edc.dgfi.tum.de/pub/slr/data/npt/ under andec and andep, 2009 months 08, 09 and 12. Acknowledge ILRS and EDC. Approximate two-way range, using prior November station positions. Pooled 129/92 forecasts, median km 12.13/406.17 vs SGP4 15.04/427.91. Mean 18.11/804.74 vs 23.98/776.24. August had no 30-day matches. Two repeatedly observed ANDE research satellites, not fragment tracking truth.
- [ ] Next develop loss over 1/3/7/30 days on separate training objects. Evaluate phase at origin, elapsed-time weighting, and actual survival with independent tracking before new event confirmation. Do not optimize on the consumed collision comparisons.

## Multi-horizon event transfer | triad-v1 and triad-low-v1
- [x] Local archived Space-Track TLE pairs, GFZ indices and MSIS profiles. With PYTHONPATH=.deps and OMP_NUM_THREADS=1 run python -m research.triad_arcs then triad_prepare, triad_fit, triad_periodic, triad_score, triad_survival, triad_diagnostics, triad_cartesian and triad_laser. Extension uses triad_low and triad_extend. Demo verified via python -m research.triad_forecast results/triad-v1/example-tle.json --extended. Outputs GCRS km. Keep experimental models separate. No default changes. 256 tests passed.
- [x] Compared a mean-element J2 Neural ODE with optional training-only periodic reconstruction, a J2-J8 Sun/Moon numerical reference plus learned integrated phase acceleration, and a signed neural residual over SGP4. Only hybrid and blend depend on SGP4 forecast positions. All use TLE-derived inputs, including epoch state conversion. Three seeds, 32 epochs, 3661 training forecasts on 509 objects, 914 validation forecasts on 129 objects at 1/3/7/30 days. 1693 training forecasts below 445 km. Learned phase rate and acceleration supervised with catalogue proxies in physical arms. Initial mean-state fit uses robust weighted residuals. Separate date-level survival model uses training catalogue decay dates and history-derived energy loss. Same-day ambiguity excluded. Its probabilities are experimental and never censor position errors.
- [x] Frozen before event scoring. Angular median blend won against SGP4 on validation medians across both altitude bins and all horizons but lost on every pooled test horizon. Held-out 970 matches on 310 objects from USA 193, Microsat-R, Iridium 33 plus Cosmos 2251 together, Cosmos 1408, Resurs P1 and August 2024 CZ-6A. Historical panels, some previously studied. Three latter groups include separate intentional collision and fragmentation cases. Test sample by deterministic hash for large groups. 328 candidate histories, 18 with no matching horizons. No training or validation object or event overlap with test. No reuse for tuning.
- [x] Low-altitude test medians in km at 1/3/7/30 days. SGP4 17.38/130.49/790.55/4196.25 vs hybrid 19.77/137.17/798.26/4046.71. Hybrid 49 wins among 91 at 30 days, four shared failures at 20000 km. Mean worse. All exploratory event-bootstrap intervals include zero. All-altitude 30-day median hybrid 459.35 vs 550.42 km, mean 2936 vs 2835. Restricted to common successes medians 413.59 vs 509.20. Test, validation, Cartesian and phase diagnostics in results/triad-v1. Finite differences at +/-2 seconds on 24 matched low-perigee examples at each of 1 and 7 days. Independent ILRS/EDC ANDE laser replay on 85/129/129/92 range measurements, same two spheres. Hybrid 30-day median range error 244.60 vs 427.91 km, not independent 3D fragment tracking.
- [x] Low-altitude median training perigee 379 vs test 236 km, just 48 of 524 training histories below 300 km vs 112 of 177 test. Added 714 training targets (273 below 300 km) in separate hybrid refit from 2021/2023/2025. Checked on 16 eligible NOAA 16, NOAA 17 and DMSP F13 forecasts. 10/3/3/0 matches, no conclusion. Keep this cohort separate.
- [x] Research references include Acciarini et al. https://arxiv.org/abs/2402.04830 for hybrid propagation, Vallado et al. https://celestrak.org/publications/AIAA/2006-6753/ for the SGP4 reference, DSST https://orekit.org/mailing-list-archives/orekit-developers/pdfbFQxf3kfZM.pdf for mean and short-period separation, ESA reentry methods https://conference.sdo.esoc.esa.int/proceedings/neosst1/paper/151/NEOSST1-paper151.pdf for fitting drag. These informed designs, not direct benchmark runs of dSGP4 or DSST.
- [ ] Prioritize held-out early, dense histories near 200-300 km with independent fragment measurements. Require wins on both typical error and large misses across several events before deployment.

## Differentiable propagation below 300 km | prop-v1
- [x] Local experiment only. From project root set PYTHONPATH=.deps and OMP_NUM_THREADS=1. ESA dsgp4 1.5.1 installed under results/prop-v1/vendor. ESA published example weights downloaded from https://raw.githubusercontent.com/esa/dSGP4/HEAD/doc/notebooks/mldsgp4_example_model.pth SHA256 c79cac09dbcaf3fb97d03b41d22b9f6c2e895fb81ef727e2cecd08b4bf48d049. Load weights only. Model context https://esa.github.io/dSGP4/notebooks/mldsgp4.html and https://arxiv.org/abs/2402.04830. ESA example uses its published normalization and default WGS84 settings. Standard SGP4 and our dSGP4 implementation use WGS72. No retraining of ESA weights on this dataset.
- [x] In sequence python -m research.prop_arcs, prop_prepare, prop_spheres, prop_archive, prop_fit, prop_epoch, prop_score and prop_laser. Historical files, tracking data, previous model weights and weather grids needed. Demo verified via python -m research.prop_forecast results/prop-v1/example.json --days 1 3 7 --esa. Chronological TLE pairs covering 7-14 days, initial mean perigee 155 to below 300 km. Output GCRS km. No new operational default. 260 tests passed including gradients, single horizon replay, range units and frozen event checks.
- [x] Three seeds per model. Development pool 4559 matched forecasts below 600 km plus 1121 validation. Fit specialists on training rows below 450 km with triple weighting below 300 km in initial fits. Physics refit doubles low weights. Independent mean J2 plus periodic reconstruction, J2-J8 numerical orbit plus phase ODE, hybrid with bounded learned B*, mean motion and anomaly before dSGP4 and learned integrated residual after it. Solar activity history, effective drag and density correction from observed decay. Density and object area not uniquely identified. TU Delft neutral density archive inaccessible. Refit with bounded epoch drift cut one-day numerical validation median from 235.30 to 19.04 km. No event tuning after freeze.
- [x] 2023-25 launch-disjoint screen. 69 below-300 km histories in reserved groups, 54 matched forecasts for 32 objects from 2022-151, 2011-037, 1994-074. No matches from 1991-082 or 2019-063. Records conditional on later tracking. Per-horizon counts 28/16/7/3. Hybrid wins 16/8/2/1 vs SGP4. Hybrid median km 177.80/553.05/1865.90/6001.92 vs SGP4 179.23/562.70/1859.98/5174.04. Independent and numerical beat their prior versions in 41/54 and 47/54 but only beat SGP4 in 10/54 and 16/54. Hybrid beats published ESA example on 26/54. Distinct event evaluation for these fits. Earlier work may have used some populations.
- [x] Separate historical Cosmos 2421 launch replay under 300 km. 342 objects, 785 matches, hybrid wins 491/785 vs SGP4 but only 357/785 vs previous hybrid. Many small wins. Three-day independent median 360.24 vs SGP4 376.24 km. Seven-day hybrid median 2442.01 vs 2439.50 km. This launch was examined earlier in the project. Treat all results as retrospective and consumed. Detailed tables results/prop-v1/scores.csv and laser.csv.
- [x] ILRS/EDC data from ftp://edc.dgfi.tum.de/pub/slr/data/npt/ andec and andep January and February 2010, plus local TLE histories. Acknowledge ILRS/EDC. 285 total laser range matches across two ANDE research spheres. Corrected two-way light time conversion before final evaluation. Approximate station geometry using November 2009 coordinates. Strictly below 300 km at issue, counts 21/23/20/7. Hybrid median range errors 5.51/32.89/78.35/2218.96 km vs SGP4 5.58/33.51/76.74/2242.97. Not fragment position truth.
- [ ] Obtain independent fragment tracks with observation times, sensor locations and object IDs. Direct neutral density validation still needed. Reserve more independent near-decay groups, prioritize one-day errors and retention of accuracy across events. No replacement of previous models on these mixed results.

## Measured density and reentry | delft-v1
- [x] Primary TU Delft service still unavailable. Used the measured columns of https://zenodo.org/records/20286697 and https://zenodo.org/records/19110462 with published MD5 checks. 208944 satellite-time measurements, 2471 three-hour bins. Pre-2007 regression on historical GFZ Ap and F10.7, predicting log change between adjacent 24h averages. MAE 0.181 vs 0.258 for persistence on 1072 overlapping later windows. Storm-selected data and orbital altitude variations limit interpretation.
- [x] With PYTHONPATH=.deps and OMP_NUM_THREADS=1, run python -m research.delft_inventory then delft_prepare, delft_laser, delft_density, delft_fit, delft_score, delft_score --test, delft_groups under research. Requires previous archives and March 2010 EDC/ILRS andep and andec observations. Use python -m research.delft_forecast results/prop-v1/example.json --days 1 3 7 for experimental GCRS km and date-based decay probabilities. Local tests 263 passed.
- [x] New residuals for frozen prop-v1 models with three seeds each. Joint along-track phase, speed and drag fit, predicted relative density change and triad survival timescale in integrated acceleration. 2116 training examples below 450 km and 1457 separate training examples by launch for gate. Prior models already trained on that pool. Validation kept separate. No new default.
- [x] Retrospective test now consumed. 344 annual histories, 340 objects, 279 with 771 matched forecasts from 101 launch groups disjoint from triad and prop panels. Initial mean perigee 155 to below 300 km. Later TLE references, missing tracking excluded from position comparisons, 20000 km failure penalty. See results/delft-v1/test.csv, groups.txt and decay.csv. Primary hybrid three-day median 126 vs SGP4 137 km, equal-launch win fraction 61.4% (95% bootstrap 52.5–69.9%). Seven-day independent median 860.53 vs previous 1069.18 and SGP4 995.03. Mixed losses at other horizons. Documented 2009-042 Breeze-M tank breakup per https://orbitaldebris.jsc.nasa.gov/newsletter/pdfs/ODQNv14i4.pdf#page=2. 37 matching histories, not a collision. March ILRS/EDC check 121 ANDE laser ranges including 41 below 300 km using approximate station coordinates.
- [ ] Seek independent fragment observations from verified collisions. Investigate initial phase and recent drag at one day, especially below 250 km. Validate on fresh events before changing defaults. Long-horizon errors remain severe. Isolate each change by ablation on development data.

## Low-perigee drag and timing | storm-v1
- [x] Historical study on unused fragments from previously studied events. New origin features estimate local phase-rate error with recent orbits, B* variation and storm recovery from completed 3-hour Ap bins. A neural network sets initial corrections and amplitudes of time-varying effective drag. Orientation and tumbling remain unobserved. Three seeds per arm on 2831 training forecasts. Choose between prop, delft and storm per arm and horizon using 474 validation examples only. Selection minimizes average log(1 + error) plus 0.25 times log(1 + median error). No operational default changed.
- [x] Numerical model validation at three days had median along-track, cross-track and radial errors 161.45, 1.85 and 15.40 km. The new correction reduced along-track error to 126.77 km. Median total error fell from 171.51 to 136.29 km on validation and 350.66 to 342.45 km on the event panel. Correction only rotates position in the predicted plane.
- [x] Matched 1995 forecasts from 982 fragments, 2022-25, first annual eligible arc with 155 to below 300 km mean perigee, 7-14 days of historical TLEs. Prior triad, prop and delft objects excluded, launch groups excluded from fitting and validation. Event families previously studied. Collision groups 1993-036 and 1997-051 combined. Future reference at later TLE epoch conditional on continued tracking. Entire panel now consumed. Primary hybrid improved all four pooled medians but Cosmos 1408 accounted for 1916 forecasts. Only two 7-day collision matches and no 30-day collision matches. Failures charged 20000 km. See results/storm-v1/summary.csv.
- [x] Downloaded public ILRS/EDC normal points from ftp://edc.dgfi.tum.de/pub/slr/data/npt/andec/2010/andec.201004 through andec.201008. 233 matched ANDE-C observations including 224 low-perigee range comparisons, repeated satellite and pass dates. Hybrid range medians worse than SGP4 at 1, 3 and 7 days. Approximate station geometry. These measurements do not validate fragment positions.
- [x] Install dsgp4==1.5.1 with the research dependencies. With previous local archives, GFZ files, weather caches, PYTHONPATH=.deps and OMP_NUM_THREADS=1, run python -m research.storm_inventory then storm_prepare, storm_laser, storm_features, storm_fit, storm_score and summarize_storm under research. Forecast via python -m research.forecast_storm results/prop-v1/example.json --days 1 3 7 using your own chronological TLE pairs in JSON. Weights and summary shared. Raw archives and example TLEs stay local. 266 tests passed locally.
- [ ] Independent fragment tracking and genuinely unseen collision events remain needed. Check sensitivity to storm timing and changing area with separate ablations before attributing gains. Long-range errors still preclude operational use.

## Independent model and data strategy | raw-v1
- [x] Opened BLACKBOARD.md. Current project title retained. Hybrid retained as a comparator.
- [ ] Evaluate a fresh raw-element model with rotating event holdouts, training-only augmentation and physical controls.
- [x] raw-v1. Run python -m research.raw_cv then python -m research.raw_summary and python -m research.raw_sensitivity with historical triad, triad-low, prop, delft and storm arc and label archives, SATCAT and dependencies available. Re-running replaces this study's outputs. Raw TLE fields only in prediction and fitting. SGP4 for validation scoring, baseline and later catalogue references. Earlier archive selection used TLE-based perigee. New test split is independent within each fold only. Never reuse these fold models on the old sealed panels as if untouched.
- [x] 5567 matched examples at nominal 1/3/7 days. Five held-out groups including both parents together for the 2009 collision. 451 fixed validation forecasts per fold. 3049 test forecasts on 1441 fragments. Four training strategies by five seeds per fold. Balancing by inverse square root of launch count, thinning only training histories and multiple available windows. Primary medians 47.72/363.29/2003.03 km versus SGP4 41.78/368.09/1943.61. Two SGP4 failures penalized at 20000 km. Results in results/raw-v1/summary.csv.
- [x] Exploratory optional J2/J3 periodic mapping after looking at the first results. Medians 44.02/358.62/2010.18 km. No default changed. Repeated validation rows in periodic.csv are the same objects evaluated under five fits. CLI example python -m research.raw_orbit results/prop-v1/example.json results/raw-v1/Collision.json --periodic . Approximate TEME positions in km, 7-14 days of chronological same-year pairs, research only.
- [ ] See BLACKBOARD.md for next controls and fresh-data requirements. Retain the old hybrid and numerical solvers. No new report, title or repository changes requested.

## Unified independent orbit-averaged model | unified-v1
- [x] No SGP4 states, propagation or teacher positions in model fitting or inference. TLE conventions and cataloguing still matter. Historical input selection used catalogue perigee and availability. SGP4 benchmark and later TLE conversion only in scoring. Combined fit uses three seeds for one set of ODE controls. No horizon input to the network. Short forecasts only, 0.5-8 days, 155-300 km initial mean perigee. Same-year history 7-14 days.
- [x] Independent analytical J2 and leading J2 squared precession, near-circular J2/J3 periodic position mapping, orbit-averaged Gauss perturbations J3-J8, Sun, Moon, eclipsed radiation pressure (assumed 0.01 m²/kg), co-rotating drag shape and bounded neural evolution of phase and drag. Rates and external field frozen at issue. Not a full Cartesian force integrator. GFZ Ap and solar flux, historical Delft relative density fit, hourly Kyoto Dst from https://wdc.kugi.kyoto-u.ac.jp/hapi/data?id=hour_dst via annual CSV requests. Acknowledge WDC for Geomagnetism, Kyoto. Use only completed bins. Retrospective data can include revised indices. NASA OMNI annual downloads incomplete and unused.
- [x] Run python -m research.unified_train and python -m research.unified_score with local archives. Reruns replace outputs. Example python -m research.unified_ode results/prop-v1/example.json results/unified-v1/combined.json --days 1 3 7 . Approximate TEME km. Data and code checksums in results/unified-v1/provenance.json. 276 tests passed.
- [x] Retrospective five-fold comparison, 3049 matches. SGP4 medians 41.78/368.09/1943.61 vs independent 41.54/349.71/1694.29 km. Each event excluded in its own fit. 451 validation rows kept out, fixed 32 epochs. Additional groups 2012-044 and 2022-151 excluded from every fit, 211 matched forecasts scored with combined model trained on 4905 examples. Both groups previously studied. Independent 2010 ANDE-C laser check, 174 ranges, seven-day improvement only. See results/unified-v1/summary.csv. No new true collision tracking or operational validation.
- [ ] Get genuinely new events. Prioritize one-day tail errors and transfer to Cosmos 2421-like populations. Run sensitivity checks for phase feedback, radiation pressure, storm response and co-rotation on development data before attribution.

## Coupled-v1 | exploratory, retain unified-v1
- [x] 18 short fits across the same five leave-one-group-out experiments and one combined fit, three seeds each. All models use raw element history and no SGP4 trajectory inputs. Same historical groups already consumed. No deployment change. Run python -m research.coupled_density then coupled_prepare, coupled_train, coupled_archive, coupled_champ, coupled_summary, coupled_diagnose and coupled_cartesian under research with the previous local archives. Re-running replaces these outputs. CLI python -m research.coupled_ode results/prop-v1/example.json --days 1 3 7.
- [x] Robust local rate and drag regression, phase offset rate, and recent variability features. New relative density forecast trained pre-2007 using the Delft-derived archives. Next-day log change MAE 0.18069 to 0.17231 over 1072 overlapping later windows. 0.18723 to 0.17096 over 468 windows with peak prior-day Ap at least 48. This subset is a proxy for disturbed conditions.
- [x] Four midpoint recalculations of gravity, Sun, Moon, eclipse and co-rotating drag along a predicted reference. New neural radial and normal harmonics via averaged Gauss equations. Original five pooled median errors 42.18/345.48/1775.15 km versus unified-v1 41.54/349.71/1694.29. Two held-out groups 6.24/35.55/250.84 versus SGP4 5.70/32.95/262.59. No consistent event advantage.
- [x] Cosmos 2421 retrospective removal of initial learned drag multiplier reduced three-day median error from 432.05 to 365.34 versus SGP4 376.24, but worsened day seven. No event-specific tuning applied.
- [x] CHAMP ILRS/EDC ftp://edc.dgfi.tum.de/pub/slr/data/npt/champ/2010/ January-September monthly normal points verified by listing size. 735 historical TLEs. One pass per day, approximate station geometry. 645 matched ranges on 227 days below 300 km. One satellite, repeated measurements. Fresh independent range check, no new tracked collision event. See results/coupled-v1/summary.csv.
- [x] Full Cartesian acceleration pilot on 110 one-day, e<0.005 validation examples. Transferred neural controls trained in the averaged solver. Gravity and forces updated every RK4 stage. One-revolution initial speed fit. Median 15.87 km at 10 s versus SGP4 12.67 and averaged model 12.30. Step change from 20 s changed absolute errors by median 0.02 km. No end-to-end Cartesian retraining. 280 tests passed before adding the standalone archive verification utility, which also ran successfully.
- [ ] New verified breakup events with direct observations still missing. Prioritize a physically consistent velocity conversion, orbital drag normalization and a separate unseen-event archive before longer training.

## Adaptive-v1 | expanded data and Cartesian training
- [x] Added 2005, 2006, 2011-2017 and 2020 from local Space-Track archives. Verified main ZIP members by streaming to EOF. WDC Kyoto hourly Dst downloaded for ten additional years (87672 hours) via annual hour_dst HAPI requests. Same directory and scheme as unified-v1. No outstanding 2005-25 annual gap.
- [x] Run python -m research.adaptive_inventory and python -m research.adaptive_expand for the independent fresh launch and training scans. Then research.adaptive_train and research.adaptive_summary. Requires previous local archives. Fresh test groups excluded every launch in triad, triad-low, prop, delft and storm arcs. Training additions allowed only from combined training launches. New training data 857 histories and 1581 matched positions on 53 launches. 6486 total training, 451 separate validation examples. Learned gates on velocity, initial drag and time-varying corrections. Effective Cd A/m proxy derived from orbital energy and orbit-averaged work against rotating air, exponential density assumption. No claim of measured area or mass. Three seeds 17, 29 and 41, 48 epochs. Predictions frozen before fresh labels loaded for scoring.
- [x] Fresh panel now consumed. 180 histories, 93 candidate launch groups. 329 matched 1/3/7 day forecasts, 145 fragments, 73 launches. Initial mean perigee 155 to below 300 km. Launch identifiers do not prove distinct breakups. Test conditional on later TLE availability. SGP4 medians 25.82/225.14/1323.21 vs adaptive 37.74/241.11/1394.38 km. Adaptive wins 50/110, 73/128 and 56/91, lower arithmetic means at all horizons. Launch bootstrap intervals include 50% throughout. See results/adaptive-v1/summary.csv. Retain previous models. CLI python -m research.adaptive_ode results/prop-v1/example.json --days 1 3 7 .
- [x] Short Cartesian pilot via python -m research.adaptive_cartesian --limit 48 --epochs 2. Frozen adaptive coefficients plus a small trainable velocity and effective-drag network. Central differences propagate loss gradients through full RK4 trajectories. Prior training pool only, e below 0.005, nominal one day, raw mean-element targets. 110 validation forecasts. Exponential density normalized with circular orbit approximation to the eccentric-anomaly integral, prior mean-longitude history velocity adjustment, trained medians 17.59/16.06/15.33 km vs 12.67 for SGP4. No failures. Longer training deferred. Tests 284 passed.
- [ ] Prioritize timing errors and robust event transfer before longer training. Obtain new independently identified collision observations. Keep this panel out of future confirmation claims.

## TLE-native study | native-v1
- [x] Independent near-Earth equations, numerical verification, joint element and state training, historical innovations, matched retraining, optional force extension, independent range replay, ESA example and tree comparisons. See NATIVE_STUDY.md for attribution, limitations, commands and scope. Nine published cases and 158 states. 289 tests passed. No operational replacement.
- [x] Three-day median km on the five held-out groups, 342.46 versus SGP4 368.09. Combined archive plus extra groups 78.36 versus 100.75. All results retrospective. Independent ANDE-C medians still worse. No direct fragment laser truth.
- [ ] Verify on untouched events. Investigate short-horizon and tail errors, fixed versus adaptive history lengths, error mechanisms across satellites and coverage at imminent reentry.

## Native transfer study
- [x] Trained four variants with three seeds each on six splits using python -m research.native_transfer_train. Validation selection minimizes mean log1p over median, mean and P90 position errors at 1/3/7 days. Frozen before test scoring. Combined and Breeze2009 chose adaptive, Collision and Cosmos1408 chose B* as primary forcing, Cosmos2421 chose adaptive and USA193 chose fixed. See results/native-transfer-v1 and results/native-transfer-log.txt. All 291 tests passed.
- [x] Historical five-fold medians 38.45/326.50/1721.89 km vs SGP4 41.78/368.09/1943.61. Combined medians 15.85/93.82/528.29 vs 17.29/100.75/600.78. Earlier native still better at combined three days, unified better at pooled seven days. All panels used in earlier development.
- [x] python -m research.native_reserve screened 9207 candidate objects from 1555 launches in 11 remaining years with prior exclusions. No eligible new arcs. python -m research.native_transfer_range checked December 2009 CHAMP via ftp://edc.dgfi.tum.de/pub/slr/data/npt/champ/2009/champ.200912 SHA256 5a0da125664d270b691a9fc2710e4ff330940d46cca5a524ae995b22faa60819. 40 observations in scope. One/three/seven-day median range errors 0.702/1.451/5.639 km vs SGP4 0.747/1.840/4.160. One satellite, small sample.
- [ ] Require new collision fragment tracking before confirmation. Check seven-day Cosmos2421 and CHAMP overcorrection and combined one-day P90. Evaluate a measured-density alternative before changing the default.
- [x] Verified MD5 of Zenodo 20070800 core archive. python -m research.native_reentry_inventory found 1114 triangulated optical points spanning 205.2 seconds at 35.60–85.31 km. Reserve separately for reentry research. No orbital training or validation use.

## Native atmospheric calibration
- [x] Evaluated 48 settings per split with existing network weights. All six validation selections used the MSIS gradient. See NATIVE_STUDY.md and examples/native_msis_summary.csv. 294 tests passed. One-page guide update in BTech_Progress_Update.pdf.
- [x] Downloaded https://celestrak.org/pub/satcat.csv (71692 records). Eight new debris IDs relative to the local catalogue, none with listed perigee inside scope. November 2009 EDC CHAMP yielded 74 candidate forecasts with perigees 300.79–304.31 km, all outside scope.
- [ ] Acquire independent 2026 GP histories and weather coverage, including support for six-digit identifiers. Preserve unseen collision families. Investigate the three group/horizon losses and validate atmospheric changes over the forecast.

## Matched height experiment
- [x] python -m research.native_height reproduces saved calibrated errors and writes height_validation.csv and height_summary.csv in results/native-msis-v1. Six focused tests passed.
- [ ] Trace signed along-track residuals and drag histories for collision objects 34447, 34095 and 33763. Test a validation-only correction across all events. Obtain archived issue-time weather forecasts for comparison with persistence.

## Reunification | Phases 1 and 2 | December 2026
- [x] Original first-14-day benchmark on all 5,896 imported histories. 5,143 eligible. Separate simultaneous event-day 120 cohort, 3,312 eligible. Retain all missing labels, archive boundaries and propagation failures. See results/cloud-bridge-v1/coverage.csv. Horizons 1/3/7/14/30/90/180 days.
- [x] Reproduced 135 E09C fixed errors exactly and matched 105 S25 coupled scores by origin and elapsed time. Replayed the archived GP comparator at all five original horizons. These historical baselines only cover their respective subsets. See legacy.csv.
- [x] Compared frozen native transfer and MSIS, independent analytical control, prefix median B*, bounded trend, midpoint and RK4 secular dynamics. Refit adaptive transfer excluding Fengyun plus validation-only MSIS settings. Final overlap.csv has zero IDs in fit or validation. Older overlapping exploratory outputs are excluded. No deployment change. 300 tests passed.
- [x] Measured trajectory errors, step refinement, phase, synchronized cloud centroids, spatial spread and distribution distances. Diagnostics are descriptive on reused events. No claim that the long-horizon gate passed.
- [ ] Phase 2 follow-up. Explain signed and unstable B*, long-arc phase and cycle ambiguity. Isolate initial mean motion from drag with prefix-only withheld arcs. Investigate 31859 separately, the Jan 1 weather exclusion, endpoint-only validity vs intermediate decay, and numerical extremes. Compare continuous drag memory timescales on validation families only. Retain near-Earth and numerical baselines. Discuss any backbone change with Ayush.
- [ ] Extend full numerical controls beyond matched subsets, test archive-edge labels separately and quantify survivor bias. Seek independent fragment tracking, issue-time forecasts, six-digit OMM and sealed 2026 families. Preserve the original cohort.
- [ ] Phase 3. Freeze a strong matched backbone, then test shared density with fixed A/m before encoder-only and joint variants. Fixed, prefix least squares, boosted residual, sequence, SGP4 and existing ODE controls. Five seeds, 30/90/180 days, individual and cloud metrics. Keep 2009 parents together for unseen-event claims.
- [ ] Phase 4. Document NASA breakup prior, anchored synthetic recovery, cloud-size and companion-shuffle tests. Distinguish effective drag from physical A/m. Keep the early breakup reconstruction objective.
- [ ] Phase 5. Seed and atmospheric ensembles, shared uncertainty and cross-object covariance, empirical interval coverage, calibrated encounter propagation and separate ESA risk-column verification. Preserve negative results and discuss scope changes.

Reproduction from Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.cloud_panel, research.cloud_fold, research.cloud_benchmark, research.cloud_replay, research.cloud_audit and research.cloud_diagnostics in that order, using python -m for each. Outputs stay under results/cloud-bridge-v1. The fold and replay have already run.

## Phase 2 | adaptive drag memory
- [x] Ran python -m research.cloud_memory_train, python -m research.cloud_memory_score and python -m research.cloud_memory_diagnostics with .deps and one OMP thread. Separate results/cloud-memory-v1. Three held-out events, five seeds, static/shared-timescale/adaptive fits, 45 runs. Both 2009 parents held out together. 304 tests passed. No original models or results changed.
- [x] Saved paired phase, rate, bound, trajectory and simultaneous distribution diagnostics. See BLACKBOARD. Adaptive memory does not consistently beat shared timescale or SGP4. No default change.
- [ ] Discuss state-dependent drag amplification before training further. Test altitude and issue-time atmospheric forcing with fixed A/m alongside identical controls, then memory with and without that forcing. Recheck Cosmos1408 acceleration, Fengyun and Iridium cloud regressions and intermediate decay. Keep Phases 3-5 and fresh event requirements above.

## Phase 3 | shared density, fixed A/m
- [x] Ran the state-dependent fixed-area study in results/cloud-density-v1, including persistence, frozen, instantaneous, memory, learned, scalar and retrospective weather controls. Three excluded families, five seeds each for network and constant fits. Same 2009 holdout. No prior model or benchmark overwritten. 309 tests passed.
- [x] Reproduction order with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.cloud_atmosphere, python -m research.cloud_density_train, python -m research.cloud_density_score, python -m research.cloud_density_train --constant, python -m research.cloud_density_score --refined, python -m research.cloud_density_audit. Use refined/ for paired results. Original pilot remains negative. No deployment change.
- [ ] Next discuss fixed-density encoder-only ablation with a documented NASA prior and synthetic recovery controls before joint training. Test whether cloud conditioning adds information beyond a global function of perigee and weather. Revisit altitude quadrature and changing weather, historical drag vs fixed area, centroid regressions and Cosmos1408 rate bias. Preserve the matched fixed branch, existing independent ODE, all planned baselines and Phase 4/5 commitments.

## Phase 3 encoder only and Phase 4 synthetic recovery
- [x] Isolated results/cloud-area-v1. Reproduce with PYTHONPATH=.deps, OMP_NUM_THREADS=1. Run python -m research.cloud_area_train, python -m research.cloud_area_train --context-only, python -m research.cloud_area_score, python -m research.cloud_area_audit, python -m research.cloud_area_synthetic, python -m research.cloud_area_exits. Five seeds, three event holdouts, fixed MSIS, no learned density or B* inputs. 312 tests passed.
- [x] NASA spacecraft prior and length sensitivity, masked Deep Sets, matched no-pooling control, trend, global median, synchronized reassignment sanity check, paired parent bootstrap, synthetic density/area ambiguity and ideal anchor tests. See BLACKBOARD. No deployment change.
- [ ] Before joint learning, investigate premature exits at the later Cosmos1408 issue date and numerical tails, model changing exposure and establish an independent density anchor. Compare against direct estimates and original memory ODE. Freeze validation and coverage gates before tests. Discuss architecture changes with Ayush.
- [ ] Synthetic work is partial. Extend beyond same-solver mean-element clouds to alternate forces, changing density, irregular schedules, noisy anchors and tracking selection. Repeat within-cloud shuffles and companion-count tests. Retain all joint, uncertainty, independent validation and risk commitments.

## Joint ODE | weather persistence and prefix failures
- [x] Separated exit causes on the synchronized Cosmos1408 day-180 panel. Encoder 74/398 exits, trailing atmospheric relaxation with existing areas 5, joint 0. Same 100 km boundary. All 74 had later catalogue references. Preserve the failed baseline.
- [x] Trained five seeds per held-out family using original and synchronized samples from other families only. Evaluated individual trajectories, failure counts, seed sensitivity, joint ablations, paired bootstrap intervals and matched cloud distributions. 317 tests passed.
- [x] Separate post hoc prefix screening in results/cloud-joint-v1/screened. Seven original histories changed, none synchronized. Three original exits removed. Treat as development only.
- Reproduce in Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1. In order run python -m research.cloud_joint_exits, python -m research.cloud_joint_env, python -m research.cloud_joint_train, python -m research.cloud_joint_score, python -m research.cloud_joint_audit and python -m research.cloud_joint_screen. Outputs in results/cloud-joint-v1.
- [ ] No default promotion. Investigate 90/180-day centroid and distribution losses, phase dispersion and transfer across issue dates. Compare training with and without cloud loss on identical samples, establish independent density/area anchors and validate prefix screening on fresh data. Remaining sync exits 30618 day 90 and 34285 day 180. Preserve independent validation, uncertainty, early reconstruction, baseline and risk commitments.

## Phase dispersion and companion experiment
- [x] Matched 2 by 2 design. Per-trajectory loss alone (point), previous joint cloud loss (cloud), point plus companion inputs (peer), both additions (both). Three event folds, seeds 0-4, original and sync samples included in all variants. Replayed seed 0 exactly for each original cloud-loss fold. No deployment change.
- [x] On Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1, after the joint run, use python -m research.cloud_phase, python -m research.cloud_phase_score, python -m research.cloud_phase_cycles, python -m research.cloud_phase_audit and python -m research.cloud_phase_compare. Requires the existing local GP histories and earlier results. Each command writes into results/cloud-phase-v1. Aggregate exports in examples/cloud_phase_*.csv. 321 tests passed.
- [x] Audited circular distributions, cycle ambiguity, fixed longitudinal cohorts, seed dependence, empty/five/up-to-50/shuffled companion contexts, coverage and exits. See BLACKBOARD for definitions and limitations.
- [ ] Next test intermediate mean-motion and cumulative phase losses on training families only. Validate cycle counts with independent tracking and screen history discontinuities before using them for supervision. Study sampling noise in 10-object cloud losses, larger synchronized batches, and contemporaneous exposure controls. Keep earlier negative findings and scientific, engineering, uncertainty and risk goals.

## Phase-aware joint Neural ODE
- [x] Completed the intermediate mean-motion and cumulative phase experiment above with an additional circular-loss comparison. Use results/cloud-winding-v2. v1 is superseded due to launch metadata conflicts. Existing models remain frozen.
- [x] Reproduce from the project root with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.cloud_winding_labels, then the same command with cloud_winding_train, cloud_winding_score, cloud_winding_audit and cloud_winding_exits in that order under research. Requires the previous local GP and benchmark caches. 326 tests passed.
- [ ] Independent tracking validation remains open. Check the Cosmos-2251 exit boundary and density versus A/m identifiability on training families. Separate individual circular and cloud harmonic terms, study batch size and exposure controls, and require consistent performance across horizons and families before promotion. Retain all earlier research goals.

## Density and A/m scale, circular losses and Cosmos-2251
- [x] Completed matched individual-only and harmonic-only circular terms, fixed density, fixed prefix area and reference-density experiments. Tested scale symmetry, history exposure, prior sensitivity, synchronized exits, cloud selection and a separate forecast-time hybrid. See BLACKBOARD. 331 tests passed.
- [x] New files in results/cloud-ident-v1. From a fresh output location with the previous caches and winding-v2 labels, set PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.cloud_ident_train, then research.cloud_ident_score, research.cloud_ident_scale, research.cloud_ident_probe, research.cloud_ident_audit and research.cloud_ident_coverage with the same python -m prefix. Training intentionally refuses an existing directory. Keep the previous models and all development panels frozen.
- [ ] Validate physical scale against independent density and/or calibrated A/m references. Check the hybrid on genuinely fresh events including real decays, test uncertainty coverage and investigate 34285 seed spread and the Iridium centroid. Further separate phase from decay errors. Retain prior uncertainty, engineering, independent tracking, cloud and risk objectives.

## External calibration, uncertainty and continuous blending
- [x] Tested the shared density and fragment A/m question alongside SGP4 on original and synchronized forecasts. Results in results/cloud-cal-v1. See BLACKBOARD for scope, negatives and data provenance. 336 tests passed. No deployment change.
- [x] Reproduction from project root with PYTHONPATH=.deps and OMP_NUM_THREADS=1 uses cached CHAMP and Swarm-A, cdflib 1.3.16 in .deps, earlier phase and ident models, GP panels and MSIS caches. Public download modules are research.cloud_observations and research.cloud_swarm. In a fresh output location run python -m research.cloud_calibration, then the same command for research.cloud_cal_score, research.cloud_cal_factorial, research.cloud_cal_audit and research.cloud_cal_contrast. No long training needed.
- [ ] Keep one decision table across all four populations and 30/90/180 days. Compare density and fragment area independently, mixed cloud distributions and centroid, individual errors and uncertainty against fixed physics, adaptive drag and SGP4. Do not promote on the synchronized median alone. Next test height-dependent density transfer with independent tracking and held-out uncertainty calibration. Resolve Cosmos-1408 phase, Iridium centroid, 34285 exit uncertainty and true decays. Preserve previous objectives including independent A/m validation, synthetic recovery and separate ESA risk checks.

## Two-altitude calibration and forecast-region check
- [x] Downloaded GRACE-A and Swarm-B density histories. Tested a two-height log-density profile, frozen issue ratio, 25-path cloud distributions and a held-family position-radius calibration at 30/90/180 days. 340 tests passed. See BLACKBOARD and results/cloud-alt-v1. No promotion.
- [x] From the project root use PYTHONPATH=.deps and OMP_NUM_THREADS=1. Dependencies include previous cloud-cal-v1 outputs and the same five-seed checkpoints. Data are cached. Optional public download modules are python -m research.cloud_alt_download grace and python -m research.cloud_alt_download. For a fresh output folder run python -m research.cloud_alt_data, then the same python -m prefix for research.cloud_alt_profile, research.cloud_alt_score, research.cloud_alt_audit and research.cloud_alt_support.
- [ ] Constrain long-term phase and spatial uncertainty without simply inflating regions. Test independent data above the calibration heights, true decays, effective A/m recovery and entirely unseen events. Preserve the separate ESA risk objective. Evaluate each change against fixed drag, SGP4 and the best existing branch on both panels, all parents and horizons. Retain the previous calibrated continuous model as a control.

## After the first review

**Checkpoint closed for presentation.** See [the handout](FIRST_REVIEW.pdf) and [speaking notes](FIRST_REVIEW.md). Aggregate CSVs are under examples/first_review. The existing defaults, fitted models and original results remain intact. The 340-test suite and three shipped demos passed. The committee can inspect the tables without the local catalogue. This checkpoint pauses experiments.

**Deferred research, pending a new direction from Ayush**

- [ ] Resolve accumulated phase errors, including whole-turn ambiguity and the Cosmos-1408 regression. Keep the 2009 parents together and retain all failed cases in scoring.
- [ ] Evaluate physically constrained stochastic dynamics. Measure sharpness alongside coverage for positions, mean motion, centroids, altitude and angular distributions. Wider regions alone do not solve undercoverage.
- [ ] Investigate centroid and spatial dispersion errors, particularly Iridium. Recheck the Cosmos-2251 exit sensitivity against independently observed decays.
- [ ] Seek independent tracking, density observations above the sampled heights, physical A/m validation and fresh event holdouts. Keep the ESA collision-risk study separate.
- [ ] Judge every candidate across all four populations at 30/90/180 days. Compare both panels with fixed physics, SGP4, adaptive drag and the current calibrated control. Preserve the original scientific objective and the engineering goal together.

## Research completion plan | 27 December 2026 – 28 February 2027
Ayush authorized R1 and R2 only. Review preparation is parked. This schedule supersedes the research pause and older March paper target. Preserve all models, raw data, negative results, and historic locks including S22. Separate new outputs. No Git, title, paper or report edits without explicit approval. Run short diagnostics locally. Give Ayush exact PowerShell commands for any job expected to take at least an hour.

Scientific question: do fragment-specific aerodynamic inference and shared atmospheric information improve free forecasts of tracked fragments and synchronized clouds on excluded events? Compare identical physical backbones. Distinguish predictive effective A/m from physical recovery. Four parents, three events with both 2009 parents together. Keep cross-event development distinct from chronological confirmation. Never reset forecasts. Use matched catalogue positions at 30/90/180 days, original prefix and event-day 120 panels, same original matching tolerances and 20000 km failure penalty. Report unavailable labels, exits, completed extremes, mean, capped mean, median, p90, paired wins, equal-parent and equal-event summaries, and cloud metrics on stated common masks. Within-event intervals cannot support population-wide inference.

1. R1, Dec 27–31 (0.5–3 CPU h). Reconcile proposal, exposure, eligibility and missingness including decay. Verify common benchmark lineage and freeze metrics. Search archive metadata once, separate unseen parents, public tracking and catalogue proxies. Use OMM if needed. Provisional fresh screen >=30 matched at declared horizon, prefer 50, smaller case study only. Seal all candidates before model evaluation. If unavailable, document and proceed without a fresh claim.
2. R2, Jan 1–7 (2–8 CPU h). After R1 diagnose state, mean motion, atmospheric forcing, accumulated turns, plane, selection and Cosmos-1408 across panels. Check convergence, train vs score integration and representative numerical controls. Select at most two justified interventions. Mandatory discussion with Ayush before R3, even if done early.
3. R3, Jan 8–21 (8–24 CPU h). Conditional on R2 and approval. Compare fixed, prefix fitted, shared-timescale, density-only, fragment-only, joint, exposure-matched peers, adaptive, frozen calibrated, SGP4, boosting and sequence controls. Same budgets and data for causal comparisons, five seeds, exclude entire events. Test incremental value against fitted physics and absent/shuffled peers with target fixed. Require meaningful improvements without systematic losses or increased failures. At most two evidence-led revisions and about 90 new neural fits. Retain existing predictor if unsuccessful. No new architecture family afterward.
4. R4, Jan 22–31 (2–8 CPU h). With frozen deterministic controls test independent synthetic breakup, mismatched dynamics, noise, known properties and independent density anchors, companion counts and shuffles. Quantify identifiability, differential decay, tracking selection and spatial evolution via centroid, angular, altitude, spread and fixed-projection joint distances. Close physical recovery with explicit limits if unsuccessful. Real breakup inversion conditional on actual early observations.
5. R5, Feb 1–8 (4–16 CPU h). One correlated atmosphere, fragment and initial-state uncertainty formulation and one calibration comparison. Target 75–85% empirical coverage at 80% nominal, sharper than transferred radii at comparable coverage and better proper scores. Show parent failures. Verify compatible NASA CARA and controlled ensemble encounters, quantify ESA covariance/radius and challenge limitations separately. No operational risk claims. SDE/CDE stretch only.
6. R6, Feb 9–14 (2–8 CPU h). Lock code, weights, hashes, preprocessing, exclusions, horizon, independent tracking checks and statistical protocol before opening any new event. Score once, no tuning or replacement. Replay headline evidence, trace all claims, failures and unresolved objectives. Only verified correctness defects permit reruns. Research freeze Feb 14.
Engineering target for a strong claim: lower pooled medians in all six cells, wins in >=20/24 parent cells, no systematic parent loss, no material tail or failure regression and positive independent transfer. Original density gate remains failed. Scientific contribution can include rigorous negative findings. Physical claims require independent recovery and calibration.
Paper window subject to explicit permission: Feb 15–18 evidence and figures, 19–22 manuscript, 23–25 critique and supervisor feedback, 26–27 corrections and reproducibility, Feb 28 paper ready. No additional automatic stages.

## R1 and R2 checkpoint | 27 December 2026 | STOP before R3
Local evidence in results/r12-v1. No change to existing models, results, paper, reports, title or Git. This supersedes earlier proposed next experiments. Work packages are complete for available data. Fresh event eligibility still requires an account export. No release of candidate outcomes, architecture selection or R3 training.

### R1 evidence and exclusions
- Downloaded Jonathan McDowell's Space Debris Clouds Catalogue from https://planet4589.org/space/debris/debriscat/debris.html as events.html (410 parsed entries). SATCAT and GP histories from Space-Track/USSPACECOM. Audit 204 launch groups with debris IDs in SATCAT, selected by 2005–26 event list or >=30 debris IDs. Only catalogue identity and timestamps for potential reserves. Scanned line-one epochs across 21 annual ZIP files, 2005–25, 18128 objects with epochs. Timing is approximate, first archived 14 days with >=3 timestamps spanning >=7 days, nearest +/-1 day, no state quality check. Older fragments may predate archive. Group counts are upper screens for this protocol, not certified event memberships.
- exposure.csv and sources.csv index explicit IDs in 53414 JSON/JSONL/CSV artifacts in 111 historical result folders (892 other CSVs lacked recognized fields). 23519 debris IDs, 1622 launch codes. Includes membership and preparation, not necessarily model exposure. Cannot prove absence in opaque caches, unkeyed lists or external work. 164 of 204 flagged conservatively. Largest unflagged historical group only 11 potential day-30 matches. DMSP F14 launch 1997-012 includes prior unrelated same-launch objects in training, too small anyway. Do not claim all historical families exhausted worldwide. Keep S22 closed.
- Primary quarantined family 2026-051 YAOGAN-50 02, 77 IDs, six digits. No prior manifest hit. Several possible release times, no defensible common event day yet (https://arxiv.org/abs/2612.16610). 1988-078 USA 32 has 26 membership-only flags and 2026-128 ZQ-2E seven IDs, exploratory only. Local GP coverage ends 2025. Exact signed-in GP_HISTORY CSV URLs and names in queries.csv. Keep exports in data/raw/space-track/sealed-r6. Run research.r12_reserve only for ID, issue-time publication, timestamp eligibility and file digest. No outcome inspection. OMM library tested on synthetic six-digit conversion, actual export and full predictor adapter pending. No claim of independent orbit truth.
- Freeze fresh screen now: report first 14 days from first observation with publication by cutoff, minimum 3 epochs over 7 days, 30-day primary and 90/180 secondary if available, +/-1 day, >=30 primary matches, no backfill or winner selection. Audit parentage, publication and availability, lock missing cases before scoring. Use predeclared 30-day median difference vs SGP4 and fitted physics, plus paired wins, tails and failures. Require negative differences with upper paired 95% endpoints below zero for strong within-family evidence. No population-wide inference. Final per-model choices, tolerance for material tail change, tests for secondary outcomes, coverage and full protocol must be agreed and locked before opening. Without usable fresh data, conclude development evidence only.
- 30 archived deterministic controls, 16102 matched object-horizons across six cells. objects.csv validates origin/target alignment, SGP4 and all previous cloud-cal object errors. scores.csv keeps all failures and >10000 km completed extremes. parent.csv and event.csv average group statistics, pooling both collision parents as one 2009 event in the latter. geometry.csv uses 1996/1460/1391 common sync successes across the 30 controls, a different mask from the 1459 stable probabilistic subset. Compare older partial numerical, sequence, boosting and hybrid studies only on their respective cohorts. Never pool incompatible studies.
- Calibrated 17/24 parent median wins vs SGP4, simple B* trend 18/24, no control meets 20/24. Shared timescale original 151/954/2640 vs SGP4 161/1028/2941 km, sync 178/1456/3464. Calibrated pooled sync 148/1186/2766 vs 174/1530/3360 but equal-event mean median 1137/3713/4470 vs 1041/3769/4397. Synchronized p90 at 30 days 8736 vs 6817. Preserve conflicting evidence.

### R2 findings and controls
- availability.csv includes missing targets, archive edges and date-only SATCAT decay status. Cosmos-1408 day 180: original 1658 eligible, 588 matched, 1010 of 1070 missing had earlier decay dates. Sync 1124 eligible, 398 matched, 683 of 726 missing had earlier dates. Original also has one matched earlier decay flag near tolerance. Same-day and unknown separate. Do not equate decay dates, disappearance and 100 km model boundary.
- motion2_original.csv and motion2_sync.csv replay calibrated matched position scores to tolerance. Also propagate every eligible Cosmos-1408 prefix to nominal dates irrespective of follow-up. Among all 1011 original and 683 sync earlier decays, only 524 and 512 crossed model boundary by day 180. Substituting later daily MSIS profiles raised counts to 672 and 563. Static baseline also crossed for two original and zero sync among later-dated objects. These are diagnostics of tracking selection and missed decay, not a validated reentry classifier.
- motion_summary.csv compares phase at actual GP epochs, not the synchronized short SGP4 reference instant used for positions. Full and stricter gap and turn consistency screens, plus identical objects across horizons. At day 180 baseline mean motion too slow for 557/567 original and 368/395 sync. Median absolute rate errors 33.80/12.10 deg/day vs 22.40/7.25 with later daily MSIS (retrospective only, changing weather and calendar, no direct density truth). Even then 539/567 and 302/395 too slow. Absolute turn errors 6.47/3.28 vs 4.62/1.83. Improved turns on 97.4%/90.6%, Cartesian wins only 51.3%/53.4%. Strict subset 131/13, so weak strict sync evidence. Same 558 original and 197 sync objects across 30/90/180 yield baseline absolute turns 0.047/0.891/6.556 and 0.023/0.751/3.399. Lowest vs highest original perigee quartile median signed lag -9.01 vs -4.60 turns. Associations are descriptive.
- Extrapolating earlier prefix rates up to 2 days to withheld final record gives median initial-phase disagreement 0.00002/0.00006 turns and rate discrepancies scaled over 180 days 0.013/0.038 turns on available paired cases, not independent state errors. Linear interpolation using actual terminal rate still misses 1.79/0.60 turns. Geometric alignment with future target angle leaves 98/69 km median, including normal error 65/41 km. No oracle used in forecasting. Supersede preliminary motion_original.csv and motion_sync.csv completely. Prefix phase check previously passed days into seconds unwrapping. Corrected units, filtered inconsistent launch labels, retained exclusions. No changes to older evidence.
- Four disposable joint training probes, seeds 0/1, integration steps 12/48, original joint loss, Cosmos-1408 excluded. SHA256 by ID holds about 20% of Fengyun and 2009 across both panels for development validation. No model export. 714 validation object-horizons at 180 days. Mean of two seed medians after 48 updates at fine scoring resolution 2100 vs 2126 km, p90 11512 vs 11123. At 90 days medians 598 vs 584 but p90 7419 vs 7662. At 30 days 52.4 vs 53.6 km. Day-180 validation log discrepancy worsened from update 12 to 48 for both 12-step seeds. Not proof of convergence. Initial monitor hookup failed before writing scores, corrected by passing model factory explicitly. No justification for blanket longer or finer training.
- forces.csv fixed 0.02 area, historical GCRS equinoctial RK4 with J2, Sun, Moon, radiation pressure and persistence drag. Twelve 30-day original cases chosen at 10/50/90 perigee percentiles within each parent. 30 vs 60 second endpoint shift at most 0.112 km. RK4 beat the reduced fixed model twice. Different initialization, frame dynamics and atmospheric quadrature prevent single-force attribution. No full rewrite warranted.
- Proposed R3 only after discussion: (1) constrain evolving drag with prefix-integrated exposure and causal time-varying atmospheric response, including residual rate bias and phase checks, (2) include earlier decay and tracked survival information in a censored development objective with separate validity and missingness accounting. Keep original matched density/fragment/peer ablations and strong simple controls, no event-specific tuning. Selection by predeclared validation summaries, not test outcomes.
- Reproduction from Z:\Major using Python 3.11 with PYTHONPATH=.deps and OMP_NUM_THREADS=1. In an isolated copy with prior caches, create fresh results/r12-v1 and supply events.html, run python -m research.r12_inventory, then r12_exposure, r12_benchmark, r12_reserve, r12_solver, r12_forces, r12_motion and r12_close with same module prefix. Do not overwrite existing evidence. 33 SHA256 entries verified in checksums.json. python -m pytest -q tests -k "r12 or cloud" passed 50, 293 deselected. No user compute job required.

## R3 protocol | authorized 27 December 2026 | freeze before development fits
Metadata-only check on three uploaded GP_HISTORY exports. SHA256 in results/r3-v1/reserve.json. 2026-051 has 64 timing prefixes and 47/38/0 possible 30/90/180 matches, 1988-078 has 19 and 14/0/0, 2026-128 has 5 and 2/1/0. No candidate orbital values, decay or model outcomes used. Keep sealed through R6 and original R1 eligibility rules. No remaining export required now.
Development only. Both panels, original 3 folds, exclude both 2009 parents together. Nested ID validation via R2 hash for each fit. Six same-budget variants x 3 folds x 5 seeds, no tuning on held folds. Legacy input control, integrated prefix plus evolving historical atmosphere, same plus censored decay loss (primary), its unit neural density and direct prefix-area controls, and companion adjustment with absent and shuffled inference checks. Fixed-area learned density and other controls from R1. Validation selects update 12/24/48 by equal-block log position error on 30/90/180 matches. Evaluate ensemble controls with <=0.5 day steps. Auxiliary boosting and sequence controls on same targets. Use 100 km crossing as a proxy only. Decay earlier than endpoint and known survival beyond it use date guard, unknown and near-boundary censored. No new permanent default.
Require >=20% lower day-180 Cosmos-1408 median absolute turns vs calibrated on each panel, less rate bias and better boundary recall with <=1 percentage point additional false crossing rate. Compare on common resolvable arcs and retain all matched failures separately. Require lower average equal-event median across six cells, no systematic parent losses and <=5% p90 deterioration per cell against calibrated for advancement. Retain six pooled wins vs SGP4, >=20/24 parent cells and fresh confirmation as independent engineering target. No R4 or reserve scoring as part of this run.

R3 execution | isolated research.r3_data cache from cloud-bridge-v1, cloud-winding-v2 labels, prefix-only atmospheric inputs and development-only SATCAT decay dates. Missing MSIS histories computed with archived lagged drivers. Six matched joint models use 12 integration steps, 48 updates, 5 seeds, validation first up to 96 hash-held rows per block at 24 steps. Legacy uses old inputs with same new loss, not a replay of historical weights. New exposure estimates integrate MSIS over each prefix at issue geometry. A trailing 7-day log profile relaxes to the 27-day background with a bounded trend from the first to last week. Only prior completed weather, no later drivers. Neural correction evolves with perigee. Decay loss uses balanced known earlier/later catalogue dates excluding +/-1 day and unknown, smooth 120 km margin with 40 km scale, weight .2. Evaluation remains 100 km boundary. Unit disables neural density. Direct fixes historical area but learns memory and initial drag. Peer adjusts density with causal same-event nearby prefixes partitioned by training and validation IDs. Shuffling only on synchronous rows. Companion checks do not establish density identification. Auxiliary prefix least squares, absolute-loss histogram boosting and single-seed time-tagged Transformer predict average secular rates through the same analytical rate map, separate from the 90 main fits. First full pilot 4.62 s after load, no long user job.

### R3 results | 27 December 2026 | no model promotion
All 90/90 main fits completed, 386.49 aggregate fit seconds excluding loading, no long job. Auxiliary models separate. 18/24/48 main fits chose updates 12/24/48 respectively. Development split IDs in split.json. Cosmos-1408 excluded fold draws from only 155 early decay-labelled object-horizons vs 6344 later records in the training pool. Excluded event has 3196 early records. Repeated horizons are dependent. Transfer under substantial selection shift. Decay dates are outcome labels only. No fresh validation scores.
- 16102 matched object-horizons. Pooled 30/90/180 km original then sync: legacy 162/1056/3022 and 156/1453/3386, evolving exposure 163/1033/3129 and 152/1215/3029, primary decay 161/1062/3018 and 156/1277/3268, peer 161/1024/2972 and 153/1187/2850. SGP4 161/1028/2941 and 174/1530/3360. Primary wins 16/24 parent medians vs SGP4, peer 17/24. Primary mean across six equal-event summaries 3153 km vs 3242 calibrated and 3190 SGP4. Simple least-squares 157/998/2812 and 165/1478/3596 beats primary at original 90 and 180 days. Auxiliary single-seed Transformer and histogram booster predict a time-dependent average drag rate through an analytic map, not an unrestricted sequence-to-position comparison.
- 2000 parent-stratified paired resamples, descriptive intervals, no multiplicity correction. Exposure vs legacy sync 90 and 180 days -238 [-348,-149] and -357 [-601,-61] km. Decay vs exposure at sync 90 days +62 [8,138]. Decay vs calibrated sync day 180 +502 [226,774]. Peer beats SGP4 on all three sync pooled medians but intervals against empty and shuffled companions include zero everywhere tested. No incremental shared density benefit established against unit variant. Direct area control beats primary at original 30 days and loses at sync 90. Do not attribute all gains to learning.
- Cosmos-1408 day 180 absolute turns against calibrated on paired valid rows 6.510 to 5.601 (566/567 original) and 3.259 to 1.481 (389/395 sync). Original improvement 14% misses 20% gate. Median signed terminal motion error -30.44 and +7.94 degrees/day respectively. Six matched sync failures 49601,49638,50124,50600,50736,51228. Legacy/exposure/decay/peer boundary detection among earlier catalogue decays 464/602/579/629 of 1008 original, 468/642/632/652 of 682 sync. False crossings among 435 later sync cases 0/6/5/12. Primary vs legacy +1.15 percentage points fails gate. Earlier R2 used different date guard. Recall improvement mainly from exposure, no clear incremental gain from survival loss. Height margin saturates after clamping and is only a proxy.
- Fixed-weight diagnostic removing extrapolated trend reduces sync signed rate bias to +0.12 deg/day, 599 early and 3 false crossings, but worsens original phase to 5.915 turns. Old prefix restores sync validity but weakens earlier decay detection. No post-hoc horizon choice. Synchronized day 180 common geometry 1451 valid across nine controls. Primary vs SGP4 equal-parent altitude W1 7.60 vs 10.76 km, angular W1 4.34 vs 4.58 degrees, centroid 327 vs 252 km, axis W1 219 vs 200 km. No overall cloud superiority.
- Scoring guard caught elapsed GP epochs up to 91.205 and 181.141 days. Resumed with ceil(2*actual maximum elapsed) when needed. No training changes. Half-step check preserved all 1480 sync day-180 validity statuses per model but median position shift on 398 Cosmos cases among successes 122/137 km primary/peer. Retain numerical caveat. 346 tests passed, 189 entries in checksums.json verified. Outputs under results/r3-v1. PowerShell from Z:\Major with PYTHONPATH=.deps and OMP_NUM_THREADS=1 in fresh isolated workspace with earlier caches. Create results/r3-v1, run python -m research.r3_data, then r3_train, r3_controls, r3_score, r3_audit, r3_probe, r3_contrasts and r3_verify with same module prefix. Never mix checkpoints after edits.

R3 close | research.r3_precision after verification. On 398 synchronized Cosmos-1408 day-180 rows, 363/726/1452/2904 steps primary medians 10081/10233/10206/10220 km and peer 9760/9702/9746/9750, all worse than SGP4 8934. No validity flips. Last doubling median shift 9.09 and 10.06 km respectively, p99 76.9 and 86.3. precision.csv SHA256 8befc0a2ae683a58d7e6c2b61e0f07075c0a020c13264463f6b8ac068be06f71. Decision: stop at the fit cap, preserve all previous controls and reserve seal. Do not promote the trend, peer or decay model. Carry forward exposure as an experimental comparison with uncertainty and numerical limitations explicit. R4 not started.

## R4 protocol | 27 December 2026 | authorized, stop before R5
Use only development cohorts and separate physical references. No R6 reads, selection, fitting, Git, paper or report changes. Isolate results/r4-v1. Freeze R3 decay network for primary A/m recovery and compare direct integrated exposure, NASA prior and noisy known-area calibration. Synthetic co-located releases with zero net impulse, three altitudes, time-varying atmosphere, unequal fragment drag coefficients, irregular noisy mean-motion histories and a separate Cartesian generator. Track domain exits and repeat at finer steps. Assess median absolute log ratio, within factor two, rank and sensitivity to density scale. Known satellite properties checked on disjoint 14-day arcs, repeated windows are not independent satellites. Retain effective A/m unless recovery is stable across density, altitude, physical references and beats direct estimation. No fragment truth claim.
On matched synchronized 30/90/180 panels measure joint 3D sliced Wasserstein distance with fixed seeded directions, compare centroid, altitude, spread, phase and selection. Account separately for full eligible population, confirmed later tracking, SATCAT earlier decay, unknowns, and false/missed 100 km crossings. Examine perigee and weather support, count and permute companions on the frozen peer model. Require consistency across parents, horizons and common validity masks. No test-directed fixes. Stop after bounded diagnostics and discuss.

## R4 close | 27 December 2026 | development only
- [x] Bounded diagnostics complete. No refit or promotion. Keep A/m as an effective drag parameter. Physical recovery, real breakup inversion and consistent superiority to SGP4 remain unproven. R6 sealed. R5 paused for discussion. Recommend keeping the deterministic controls frozen and testing correlated scale, fragment and initial-state uncertainty against transferred radii under the R5 gates above.
- Synthetic release used 64 paired fragments, mass-weighted zero net impulse and 10 m/s RMS, circular 450/650/850 km, Cd 1.9–2.5, 3 density scales and nine noisy epochs over 14 days. Separate Cartesian RK4 with rotating drag and a transient shares the MSIS background, lacks full perturbations and catalogue fitting. One exit below 120 km among 576, no exit flips at 10 vs 20 s. Frozen Cosmos-1408-excluded decay ensemble within factor two 98/96/82%, Spearman .925/.907/.785 by altitude across scales. Clean 850 km reaches 100% within two. Learned/truth medians .625/.942/1.468 at .65/1/1.6 density. Median absolute log10 errors .214/.048/.169 vs direct .181/.042/.214. A noisy external scale gives .049/.046/.047, illustrative only, one draw per scenario. No stable learned advantage.
- 122 disjoint GP windows within five reference objects, repeated measures. Reference ratios for 12388,14483,23278 from Table 1 https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2025AV002079 (apogees exceed profile ceiling), ANDE 35693/35694 nominal diameter and measured weights https://ilrs.gsfc.nasa.gov/docs/andehw.pdf . Learned medians 69–78% of reference. Post hoc divide by geometric mean learned/reference of other satellites' latest windows ending 1–30 days earlier. Matched absolute log10 median .149 to .065 on 109 arcs. Separately divide by CHAMP/MSIS median log-scale correction (exponentiated) using >=3 sampled days in [floor(end)-14,floor(end)-1). ANDE 44 arcs .132 to .089, corrected medians still 79/82% of reference. No publication timing guarantee or independent fragment truth. Shared biases also include Cd and orbit processing.
- At 450 km flat/projected 180-day mean forcing relative to subsequent archived MSIS .612/.643 original Cosmos-1408 vs .860/1.027 sync. Consistent with issue-date sensitivity, incomplete explanation of phase. Model proxy only. Sync companion caps 1/5/10/25/50 give pooled day-180 medians 2896/2867/2859/2858/2850 km vs five permutations 2856–2921. At 90 all permutations beat 50. No stable benefit. Reproduction max difference <.000002 km.
- Equal-parent 256-direction position sliced W1 km on common synchronized tracked rows 30/90/180 decay 96.02/191.76/223.01 vs SGP4 95.89/200.97/218.16. Wins 5/12, pair masks 4/12. Only Cosmos-1408 drives 90-day gain. Day 180 pair masks 231.65 vs 218.57. All common counts, centroid, spread, altitude, axis and angle metrics reproduce R3 exactly. Survivor-only geometry cannot establish whole-cloud skill.
- Original Cosmos-1408 day 180 earlier SATCAT decay hits by initial perigee <400, 400–450, 450–600 km 316/367, 245/536, 18/105. Matches 34/405, 254/827, 300/426. Total hits 579/1008, false exits 2/638, censored 12 vs sync 632/682, 5/435, 7. Bands -1 total, 0–3 split at 400/450/600. Catalogue dates and 100 km crossings are proxies. First prefix epoch minus event-date midnight across original.json has median 41–57 days by parent, 0/5143 in first calendar day and 5 in first seven. No defensible observed release reconstruction here. Reopen only with early independent tracking.
- Fresh isolated output directory results/r4-v1 with existing development caches, PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.r4_recovery then same prefix for r4_anchors, r4_peer, r4_cloud, r4_close. python -m pytest -q tests passed 349. checksums.json lists 17 files. No long run needed.

## R5 protocol | 27 December 2026 | development only
Freeze R3 decay as a diagnostic center, no model promotion. 24 antithetic trajectories per object with shared daily log density AR(1) (SD .30, 27-day e-fold), independent fragment log effective area SD .20, initial relative motion SD 1 ppm and phase displacement SD 1 km. Sensitivity assumptions, not measured covariance. One multiplicative 80th percentile calibration on other-family R3 validation objects using the same frozen fold, separately per panel and horizon. Early stopping reused those validation objects, so no conformal guarantee. Compare raw, adjusted and archived SGP4-transfer radii around identical centers on all matched targets with 20000 km failure penalty and valid-only sensitivity. Require 75–85% coverage in six pooled cells, narrower median and lower pinball loss vs transfer at comparable coverage, inspect all parents. Compare raw position energy to archived ensemble and inspect exits. No tuning on misses. Separately verify NASA CARA compatible cases and finite-window controlled encounters, audit ESA covariance, radius sensitivity and challenge limitations. Stop before R6. No reserve reads.

## R5 close | 27 December 2026 | stop before R6
- [x] Development-only uncertainty and risk diagnostics complete. No deterministic refits. Keep transferred radii as comparator. Do not promote adjusted radii, claim family calibration or equate position ensembles with operational conjunction covariance. Discuss before locking or opening R6. Reserves untouched. Paper deadline 28 February 2027.
- Use results/r5-v1/*_aligned.csv. Preserved preliminary unsuffixed scores, scales and coverage CSVs and two superseded Cosmos-1408 NPZs. First pass omitted the extra R3 integration step for this fold at 90/180 days (max center shifts 125/921 km). Restored 183/363 steps and reran both. Final 16,102 centers and validity match exactly. R3 numerical caveats remain. Other folds unchanged. Repeated object-horizons and two 2009 parents are dependent. No generalization guarantee.
- 24 antithetic paths and one fixed fold-specific 80th percentile error/raw radius multiplier (1 km floor, 20,000 km cap), 160–574 other-family calibration rows per cell, reused R3 early stopping subset. Atmosphere shared by calendar day, area shared per ID over panels and initial perturbations independent per prefix. Empirical higher quantiles. Original then sync at 30/90/180 days, adjusted coverage 78.0/78.1/75.8 and 78.6/77.7/78.3%, transfer 76.4/81.0/81.3 and 79.3/80.9/80.7%. Only 7/24 adjusted parent cells in 75–85%. Sync Fengyun 59–62%, Cosmos-1408 97–99.8%. Median narrower 3/6. Adjusted pinball loss 559/955/1178 and 549/1054/965 km vs transfer 468/640/929 and 544/697/892. Worse 6/6 even on stable or live masks. 10 invalid centers, 766 invalid draws. Counting benchmark penalties as covered at cap can inflate coverage. 1538/1565 capped adjusted radii from Cosmos-1408. Large scale factors applied to already dispersed phases give uninformative bounds. Synchronized day 90 capped rows contribute 73% of excess loss. No post hoc retuning.
- Raw empirical position energy lower than archived calibrated ensemble in 5/6, exception sync 180 (3074 vs 2917 km). Centers differ, cannot isolate dependence. Twelve-path sensitivity preserves ranking but raw coverage shifts several points. Post hoc synchronized centroid energy on all-path-valid objects improves 6/12 against mean of 100 independent within-object path permutations with same marginals. Only 291/398 Cosmos-1408 sync 180 stable. Insufficient evidence of shared-weather benefit.
- NASA CARA source https://github.com/nasa/CARA_Analysis_Tools/tree/4d1d54e69f8c425084c6b9dba0ff76ed9201badd . Circular positive-definite 2D cases Omitron and Alfano 1–11 all pass 0.001 relative tolerance, worst 0.000112. This verifies the plane integral only. Controlled two-body 262144 draws per case. Independent Pc .09333 vs simulated .09286, correlated .05137 vs .05134, both inside exact 95% intervals. Flagged window edge .39342 vs .29660 [ .29485, .29835 ], 130901 boundary minima. Never extrapolate plane agreement to truncated windows or operational risk.
- ESA training subset, 8287 eligible events, latest >=2 days, final <1 day, 67 final high-risk messages. All position covariance blocks positive definite. Assumed common radial, circular target, approximate secondary transverse orientation, independent objects. Hypothetical combined radii 1/5/10 m produce 80/379/599 alerts at 1e-6. Parallel axes at 5 m change 133 decisions. No unique hard-body radius, exact frame transform, debris linkage or observed collision label. https://kelvins.esa.int/collision-avoidance-challenge/scoring/ . Persistence F2 .4167, positive MSE/F2 18.896 log10 or 1.198e-7 probability as scale sensitivity only. Earlier boosted classifier outputs class scores, cannot stand in for continuous final risk. No official test or leaderboard claim.
- Reproduce from Z:\Major in fresh results/r5-v1 with existing caches, PYTHONPATH=.deps and OMP_NUM_THREADS=1. python -m pip install --target results/r5-v1/vendor xlrd==2.0.2 then python -m research.r5_fetch, same module prefix for r5_paths, r5_score, r5_joint, r5_encounters and r5_esa. 353 tests passed via python -m pytest -q tests. 44 SHA256 entries verified including archived preliminary results. No hour-long runs. SDE/CDE stretch deferred under stop rule. R6 not started.

## R6 protocol proposal | 27 December 2026 | STOP for discussion before any reserve access
- [x] Development-only preflight. No new reserve, digest-file, candidate state, target or result reads. No refit, model replacement, Git, paper, report or title edits. Prior R1 eligibility and R3 timing-only screen remain binding. results/r6-protocol-v1/development.csv and draft.json (SHA256 440323947843c9f83cd04e3566255d13862441f2fc4304e6fa9852f9d715a71c) capture development results and 35 verified source, input and checkpoint hashes. Draft only. python -m research.r6_preflight from a fresh output location with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Replayed all 16102 shared trajectory errors to 1e-5 km absolute tolerance and checked native states, training ID separation, synthetic 123456 OMM initialization, epoch selection and bootstrap. 356 tests passed. This does not establish parity of the full future OMM feature adapter.
- [ ] Decision requested from Ayush. Select shared-timescale Memory Neural ODE as sole primary for the original-prefix day-30 question. Effective drag relaxes analytically toward a prefix-derived asymptote. No explicit density retrieval. No project-wide promotion. Original day 30 across 4203 matched objects, shared median 151.34 km vs unmodified SGP4 161.24 and R3 least-squares fitted drag 156.50, strict individual wins 2248 and 2138 respectively. p90 8872 vs 8990 and 8999. Shared beats SGP4 on 4/4 original 30-day parent medians but 0/4 synchronous 30-day and 16/24 overall, 4/6 pooled. Fails the broad engineering gate even if a new cohort succeeds. Development-informed selection. The fresh cutoff is fixed while original development uses last prefix epoch, so the tasks are close but not identical.
- Proposed deployment uses all three cloud-memory-v1 fold files with their own standardizations, clipping and five shared seeds each. Equal arithmetic mean of the 15 start, asymptote and tau triplets once per ID, then evolve. No position averaging or fold selection. Development replay used five held-family seeds only. The 15-fit deployment is new. Mandatory controls WGS72 SGP4 from last available GP and R3 least_squares (through-origin signed drift vs age on eligible un-Kozai prefix motions, age >=0.25 day, clip fitted rate at zero, constant-rate evolve). No training. One descriptive scientific comparator, the existing cloud-cal anchored branch, 15 paired individual/point seeds with fixed gate, average log area plus bias and log tau, arithmetic initial rate, trailing 27 profiles with previous-day drivers, ceil(2*elapsed days) integration steps per object. No contemporaneous external density assumed. Neither R3 variants nor R5 adjusted radii can replace the primary.
- Proposed screen: only 2026-051 frozen quarantine IDs. R3 timing upper screen 47 possible primary, 38 day 90 and zero day 180. Leave 1988-078, 2026-128 and S22 closed. Before running, verify family file against existing R3 digest, exact ID list and development exposure, launch and debris classification. Report launch-family transfer only unless independent parentage and release evidence establish one physical breakup. No common release clock or synchronized fresh panel. Contamination, changed input, unsupported schema or unresolved family attribution blocks confirmatory claim. Never substitute another family. No post-outcome selections.
- UTC cutoff first archived epoch +14 days. Use distinct epochs with epoch and creation <= cutoff, >=3 spanning >=7 days. Latest then-available revision per epoch, identical duplicates collapse, conflicting equal-time revisions or missing required metadata flagged explicitly. Use WGS72 OMM numeric fields without truncating IDs, epoch or elements. Require valid finite near-Earth prefix inputs (period <225 min), consistent identity. Record every exclusion. Forecast from last accepted epoch including gap to issue with no reset. Select nearest epoch to cutoff +30/90/180 days inside inclusive ±1 day, earlier on ties, first published target revision, no replacement of unusable targets. Reference TEME at that GP epoch via its own SGP4 epoch state. Lock eligibility, missingness and reference validity ledger before scoring. Separate short histories, late publication, archive edges, absent targets, invalid references and model failures. No inference of decay from absence. Fewer than 30 valid paired reference objects at day 30 means descriptive only. Secondary horizons descriptive regardless of size, absent ones unavailable.
- One score per matched ID per horizon. Euclidean position error km including 20000 km for invalid propagation, nonfinite outputs or model boundary failure, retain completed extremes. Report n, failures, completed >10000 km, mean, capped mean, median, linear p90, paired wins/ties/losses and common-success sensitivity. Primary statistic per control = difference of sample medians shared minus control. Same sorted numeric IDs, 10000 paired object bootstrap replicates (NumPy default_rng 606, percentile 2.5/97.5). Require both upper endpoints <0, both observed differences <0, p90 <=1.05 times each control and no additional failure count vs either for success. Joint all-required decision, no disjunctive claims. Publish failures even on a median win. Fragment dependence limits intervals to conditional within-family diagnostics. No multiple secondary tests, power claim or global superiority.
- Descriptive 80% radii around shared only via cloud_alt_audit transfer rule using all original development SGP4 residuals at the same horizon, ordered by archived gate weight with numeric ID tie break. Window ceil(2 sqrt(N)) centered on left insertion rank clipped to bounds, higher quantile. Report coverage, median radius, pinball loss, failed centers and live-only sensitivity. No target recalibration. Missing forcing blocks atmospheric and gate diagnostics explicitly. No impact on primary inclusion. Catalogue agreement only. Independent tracking would require verified same-ID, same-epoch independent ephemerides, time/frame alignment and separate scoring. Existing physical references, ESA messages and CARA checks do not qualify. Keep previously failed physical, calibration, cloud and engineering objectives visible.
- [ ] After agreement and before any opening, finish isolated OMM adapter and score-only runner, test end-to-end with synthetic and development records including delayed publication, duplicates, failures, tie breaks and six-digit IDs. Freeze exact code, dependencies, training ID lists, weather inputs, fitted weights, candidate membership, thresholds and commands in an immutable versioned manifest. Verify against previous seals only upon authorization. One evaluation with a separate immutable output folder. Only documented correctness defects permit reruns preserving originals. Discuss and secure explicit unseal permission first. Research freeze 14 February 2027, paper deadline 28 February. No long jobs pending.

## R6 technical lock v1 | 27 December 2026 | STOP pending explicit unsealing authorization
- [x] Ayush approved the shared-timescale Neural ODE and technical lock only. The preceding R6 proposal now defines the protocol, superseding its pending model choice and implementation items. No validation export, archived reserve digest or outcome was opened in this step. No authorization receipt or evaluation folder exists. No Git, model training, paper, report or title changes.
- [x] Read-only results/r6-lock-v1/manifest.json SHA256 cd775bd8c84145d8cc809d264854c0b402c19cc1decac9ce77334904fbdf222a. The pinned digest is the integrity check. The manifest includes 96 file hashes, the 9 checkpoint ID lists, versions, rules, development pools, GFZ weather, MSIS parameters, source and tests. R1 quarantine and query hashes bind the membership source. The prior R3 export digest check is explicitly deferred until permission. The approved primary averages all 15 shared start, asymptote and timescale triplets before evolution. Its 15-fit transfer performance is unknown. Fixed SGP4 and least-squares comparators, anchored secondary and descriptive transferred radii. No recalibration.
- [x] research/r6_models.py, r6_evaluate.py and r6_lock.py implement numeric WGS72 OMM features, microsecond UTC publication cutoff, duplicate and reference rules, eligibility and missingness ledger written before prediction, all-required paired gate, separate failure and common-success summaries, one-shot output and source guards. The gate applies only to 30 days with >=30 matched references. The 90/180-day outcomes are descriptive. Catalogue launch-family agreement only. No evidence of independent tracking or single physical breakup inferred.
- [x] Synthetic six-digit full 30/90/180 run, delayed creation and revision checks, invalid references, simulated failure veto, missing approval, repeated-output and tamper guards passed. Four original 30-day development fixtures (29784, 34099, 34327, 49587) exercise conversion and replay shared, SGP4, least squares and anchored to <=0.001 km against archived errors with the corresponding development fold. Earlier 16102 shared replays remain valid. 362 tests passed in 44.28 s. Fresh-process offline verification passed. No long run required.
- Safe offline verification only from Z:\Major in PowerShell with $env:PYTHONPATH='.deps' and $env:OMP_NUM_THREADS='1' then python -m research.r6_lock verify --digest cd775bd8c84145d8cc809d264854c0b402c19cc1decac9ce77334904fbdf222a. Do not rebuild over v1. No unsealing command authorized.
- [ ] Only after explicit permission for 2026-051, verify prior family SHA256 and bind approval to this manifest and source via the separate receipt. Confirm original membership, exposure and export integrity. Real export schema, availability and identity remain unchecked by design. Stop on mismatch. Score once under the lock. No replacement, no tuning, no other family or S22 access. Document any verified correctness defect before a separately versioned rerun. Research freeze 14 February 2027, paper deadline 28 February.

## R6 v1 authorized attempt | 2026-051 only | stopped before scoring
- Ayush explicitly authorized one evaluation of 2026-051 only. Offline manifest cd775bd8c84145d8cc809d264854c0b402c19cc1decac9ce77334904fbdf222a and frozen inventory, query and exposure checks passed. All 77 IDs present, no extra IDs. Matched original download by SHA256 c221b0e4cc28f1ed935d84dd603eae8d7c60d85eb58c45d5039c5fb0da8c83b3 to the R3 family seal and created a byte-identical 2026-051.csv at the locked path without modifying the original. Other validation exports and S22 remain sealed.
- Invoked the locked runner once. research/r6_evaluate.py ledger raised membership mismatch before any prediction or eligibility output. results/r6-evaluation-v1 contains receipt.json only. No score, success/failure decision or new eligibility counts. Preserve v1 and its guard. No rerun, no model or protocol edits. 2026-051 is now unsealed for identity audit and remains outcome-blind.
- Metadata diagnosis on this family only. All 6506 rows carry the launch prefix. 6492 DEBRIS and 14 UNKNOWN. Each UNKNOWN is the earliest published entry for a different ID subsequently labelled DEBRIS. Only one has a DEBRIS revision at the same epoch. Dropping individual rows could shift the issue clocks. A separate identity guard would also fail for 100564 (137 C, 1 D) and 100565 (109 D, 2 C). These two IDs are disjoint from the 14. No inference of actual trajectory swaps. The original timing-only R3 screen did not test these conditions.
- STOP for discussion. Recommend a separately authorized, versioned amendment before any scores. Quarantine all 16 affected IDs in full, record each exclusion, retain original clocks, weights, comparisons and >=30 matched reference threshold for remaining 61 candidates. Strict subset limits scope and can induce selection bias. Describe any results as amended validation, never as completion under v1. No substitution or opening of other events. No Git, title, paper or report changes.

## R6.1 authorized amendment | 2026-051 only | before scoring
- Explicit authorization for one amended evaluation. Verified original manifest, all membership and overlap checks and byte-identical authorized source against the prior receipt. Separate results/r6-lock-v1.1/manifest.json SHA256 f14e1aee67e7ba9d6d92967df5b66fa8005453c64b66daa51ba231865080525a. Excluded every row of IDs 100572, 100573, 100574, 100575, 100584, 100588, 100589, 100590, 100591, 100592, 100603, 100804, 100815, 100821 (UNKNOWN history) and 100564, 100565 (conflicting designations). 61 unique retained IDs and designations. research.r61_lock delegates to original frozen evaluator, no change to clocks, features, models, controls, metrics or thresholds. Strict identity subset can induce selection bias. All other reserves remain sealed.

## R6.1 result | 27 December 2026 | one amended evaluation complete
- [x] 2026-051 only. Single execution, no model change, tuning or rerun. Original v1 preserved. results/r6-evaluation-v1.1/complete.json binds summary SHA256 fd10e6626a12113168b10924d6275a0ba19f553ccb565a1a5276e9915d2066c9. Verified manifest, summary, eligibility and object hashes and exact correspondence of all 59 unique scored ID-horizons with the locked ledger. All other validation exports and S22 remain sealed.
- 77 inventory IDs minus 16 whole-ID exclusions, 61 retained, 13 short/late, 48 eligible. Day 30 matched 33, 10 gaps and 5 without later records. Day 90 matched 26, 22 without later records. Day 180 unavailable. All four methods zero propagation failures. Selection limits conclusions to matched catalogue trajectories within the amended launch-family subset, no independent ephemeris truth or population inference.
- Primary day 30 joint gate FAILED. Shared median 1078.80 km vs SGP4 2615.76 (58.76% lower, 21/33 wins), difference of medians -1536.96 km paired bootstrap 95% [-2800.25,-475.24]. p90 6304 vs 6641, SGP4 comparison passes. Fitted least squares median 1527.36, shared difference -448.56 km [-1236.52,+613.16]. Shared wins 13/33, p90 10.66% above fitted 5697 km exceeds 5% tolerance. Shared mean 2620 vs fitted 2319 and SGP4 3601. Descriptive check on stored errors only, median of paired shared-minus-fitted differences +63.37 km, explaining why the lower aggregate median does not mean typical paired improvement. Anchored median 4118 km. Transferred radius 80% coverage 28/33 (84.85%), median radius 4149 km.
- Descriptive day 90 medians shared 10442, SGP4 8481, fitted 10960, anchored 9496 km. Shared 23.12% worse than SGP4 with 10/26 wins. Transferred coverage 18/26 (69.23%), median radius 12938 km. No secondary promotion or horizon selection. Retain the bounded day-30 result vs SGP4. Added benefit over fitted drag and consistent outperformance remain unproven. Recommend freeze these outcomes, no reuse for tuning, discuss remaining scientific claims and limitations before any new work. No Git, paper, report or title changes.

## Attribution audit | development results only | STOP for discussion
- [x] Existing archived scores only. No new fits, rollouts, resampling, model changes or validation reads. R6.1 remains frozen and other reserves sealed. User prioritizes immediate completion, no calendar waiting. Only TASKS.md and BLACKBOARD.md updated.
- Joined results/cloud-memory-v1/{original,sync}_scores.csv at 30/90/180 days to results/r12-v1/objects.csv and results/r3-v1/objects.csv on panel, cloud, h and id. 16102 unique object-horizon rows in each (4203/3700/3254 original and 1996/1469/1480 sync). Verified elapsed days to 1e-8 and overlapping shared/static/adaptive/trend/SGP4 error columns where present to 1e-6 km. Both collision parents form one event. Counts are descriptive with repeated IDs, horizons and correlated parents. Use cloud-memory-v1 fixed here, NOT the unrelated R12 fixed-area column.
- research/cloud_memory.py, cloud_memory_train.py and cloud_memory_score.py. Identical analytical propagation and decoding. fixed holds the nonnegative latest B* response adjusted by a bounded prefix trend constant. static learns a correction to that rate but holds it constant. shared learns start correction, long-run median/trend mixing and one global tau per fit. adaptive adds prefix-specific tau. All three learned variants used identical 11 inputs, event-excluded original-prefix training, phase and motion loss, 50 updates, seeds 0–4 and parameter averaging. Sync tests transfer to another issue epoch. swap_tau reuses adaptive endpoints with shared tau, a post hoc substitution. Three fold-mean shared timescales 11.48–15.62 days.
- Pooled medians km original then sync at 30/90/180 days. fixed 156.3/1003.9/2812.7 and 165.1/1448.3/3164.6. static 161.5/1085.4/2976.2 and 192.9/1710.4/3755.5. shared 151.3/953.9/2640.3 and 177.7/1455.9/3463.8. All five memory controls zero propagation failures. shared beats static in 6/6 pooled cells, 15/24 parent cells, 15/18 event cells and 29/30 corresponding seed-cell medians in archived summaries. But static loses all six pooled medians to fixed. shared beats fixed in 3/6 pooled (all original, no sync), 14/24 parent, 11/18 event cells and 7774/16102 paired rows (51.4% original, 41.3% sync). Equal-event mean of medians favors shared over fixed in 4/6, so the pooled reversal is not universal. Shared beats R3 least_squares on 5/6 pooled but 13/24 parent medians. Adaptive beats shared in just 1/6 pooled and 8/24 parent cells, and beats swap_tau only 1/6 pooled. No evidence for adding adaptive tau complexity.
- Attribution limit. Shared beats the trained static parameterization, but allowing relaxation also adds an endpoint and changes fitted starts. R3 least_squares fits a constant rate. cloud_dynamics trend uses a different propagation map. MSIS relaxation, older transient models and swap_tau do not isolate the endpoint network. No matched non-neural relaxation control located. Shared tau is not a shared atmospheric measurement. No defensible causal attribution of gains over SGP4 to the nonlinear network alone.
- [ ] Recommendation for discussion only. If claiming incremental value of the hidden layer, run one matched development-only bounded regression with two affine endpoint logits on the same standardized 11 features, identical output bounds, learned global tau, loss, folds, budget and scoring. This isolates the hidden layer while preserving relaxation and feature access. Compare both panels, parent medians, paired outcomes, tails and failures. One pass, no tuning, no new validation, no model promotion. If finishing without that comparison, limit claims to the complete predictor and observed control differences. No experiment authorized or started.

## Final attribution protocol | approved development comparison
- Isolate results/attribution-v1. Only replace the shared Memory hidden network with two affine logits on the same 11 standardized features. Identical zero initial output, bounded readout, global relaxation time, original-prefix folds, loss, full-batch AdamW, 50 updates, seeds 0–4. Zero initialization makes the affine fits deterministic, count identical seeds once for interpretation. Average parameters before propagation. Use archived neural weights, identical clocks and 20000 km failures. No tuning, promotion, R6.1 reads or reserve access.
- Compare shared minus regression median and paired wins across original and synchronized 30/90/180 days, parents, event-weighted summaries, seed robustness, p90, mean and failures. Descriptive parent-stratified paired 95% bootstrap intervals within each pooled cell. Repeated observations do not establish independent event replication. Require consistency across panels, parents and tails for a broad nonlinear advantage. Stop model experiments after this pass and discuss integration implications.

## Final matched comparison complete | stop for scientific discussion before integration
- [x] results/attribution-v1. Original training IDs and normalization exactly reproduced in all three excluded-family folds. Two affine logits (25 total coefficients including global tau) reuse shared ODE, clipping, anchors, nonlinear bounds, objective, data, optimizer and 50 updates. Five full-batch runs per fold identical from zero initialization, one distinct regression per fold. Same initial outputs as shared. Regression tau 17.66/17.13/10.87 days vs shared seed means 15.62/15.32/11.48 excluding Fengyun/2009/Cosmos-1408. Total optimizer time 2.87 seconds. No hyperparameter search or retraining of shared. All 16102 archived shared errors and status flags replayed, all 30 seed-cell medians verified.
- Shared vs regression pooled median km at 30/90/180 days original 151.34/953.91/2640.32 vs 156.89/972.15/2670.66. Sync 177.71/1455.90/3463.84 vs 176.45/1374.09/3364.01. Shared minus regression paired parent-stratified bootstrap intervals (2000 resamples per cell, seed 607) [-9.48,0.31], [-44.00,11.80], [-97.64,51.72], [-6.53,12.05], [-23.36,172.45], [-139.25,253.22] km. Each includes zero. Shared wins 12/24 parent medians, 9/18 event medians, 3/6 equal-event averages, 15/30 seed-cell medians, 8136 rows vs 7678 with 288 ties. Repeated horizons and seeds dependent. Shared p90 lower 3/6, mean lower 2/6, no failures for either. Cosmos-1408 median differences +250/-77/+349 and -296/+445/-241 km. At original 30 days pooled advantage 5.55 km reverses to an 82.32 km disadvantage when events receive equal weight. No consistent incremental benefit of the hidden layer, no proof of equivalence. Both models estimate bounded rates from data. This isolates hidden-layer value, not learning vs no learning. Neither meets the consistent SGP4 target (shared 16/24 vs regression 13/24 parent wins). No further model search recommended.
- Reproduction from project root in a fresh output location with PYTHONPATH=.deps, OMP_NUM_THREADS=1, python -m research.attribution then python -m research.attribution_audit. python -m pytest -q tests passed 364. 36 input, code and output hashes verified. R6.1 results untouched, no other event opened. No Git, paper, reports or title changes.
- [ ] Recommendation for discussion. Keep the shared ODE as the frozen evaluated research propagator for tracked prefixes with explicit comparison against regression, fitted physics and SGP4. No operational superiority or independent validation of regression. Next substantial milestone is one integrated simulator workflow. Reuse existing simulator, breakup, release and encounter code. Separate synthetic release physics from catalogue propagation until enough prefix history exists. Test mass, momentum, energy budget and differential decay before calibrating observable breakup distributions on development data with selection explicitly modelled. Use common epoch, frame and units for close-approach screening and refined TCA. Require independent covariance and hard-body radius assumptions for collision probability, retain controlled Monte Carlo and edge checks. Deliver reproducible tracked and synthetic runs, synchronized visualization, failure and uncertainty displays. No new stage started. Batch routine work once scope is agreed.

## Chat 5 close | 27 December 2026 | current task list

Read [the session handoff](progress/CHAT_05.md) and [design recommendations](BLACKBOARD.md#chat-5-close--design-recommendations). This supersedes the earlier review-first priority. Review 1 remains deferred until Ayush explicitly returns to it. Work toward completion without waiting for phase dates. Keep responses concise and batch routine steps within authorized scope.

### Completed and frozen

- [x] Finish R1–R5 development diagnostics, physical and cloud checks, uncertainty calibration and controlled encounter verification. Preserve unsuccessful objectives.
- [x] Select and lock the shared-timescale ODE for tracked prefixes. Preserve the stopped R6 v1 attempt and the single completed amended R6.1 evaluation. The joint criterion failed. No further scoring, tuning or reserve access.
- [x] Audit attribution and run the matched regression comparison. Record 364 passing tests. Close this model comparison without promoting another model.
- [x] Save Chat 5, the action list and the recommendations separately.

### Next major milestone proposed for discussion

- [ ] Agree on the integrated simulator scope and acceptance checks as one package. Reuse existing research code. Work below is planned, not yet implemented as a unified system.
- [ ] **Propagator.** Expose the frozen shared model and explicit regression, least-squares and SGP4 comparisons through one interface. Record epoch, frame, units, prefix availability, model version and exit status. Verify archived development predictions and disagreement cases. Keep synthetic initial states separate from tracked prefixes.
- [ ] **Breakup.** Reconcile the current generators and reconstruction code. Enforce mass, momentum and energy checks. Test known synthetic releases and differential decay. Fit only quantities supported by development observations, with tracking selection and unobserved fragments documented.
- [ ] **Collision prediction.** Connect candidate screening, closest-approach refinement and uncertainty propagation. Check frame and unit conversion, finite-window edges and correlated errors. Validate against controlled trajectories, NASA fixtures and Monte Carlo. Show missing risk inputs explicitly.
- [ ] **Simulator.** Deliver reproducible tracked-cloud and synthetic breakup scenarios with synchronized playback, model overlays, decay and failure accounting, encounter drill-down and exportable settings. Verify end to end using development and synthetic data.
- [ ] **Final evidence check.** Document accuracy by horizon and parent, tail errors, selection, runtime and remaining limitations. Keep operational risk, actual breakup recovery, physical density/A/m and consistent SGP4 superiority open until independently supported.

No Git, title, paper or report changes without explicit permission. Keep all other validation events sealed. Run short jobs locally and provide exact commands for jobs expected to take at least an hour.

## Integrated development milestone | 27 December 2026 | approved plan and acceptance criteria
Ayush authorized the whole workflow. Review 1 remains parked, paper deadline 28 February 2027. Keep R6.1 frozen, no reserve reads or use for calibration. No Git, manuscript, report, title or prior artifact changes. Add a separate local application with a development-only data allowlist, reproducible controlled scenarios and isolated results. Batch implementation, diagnostics and corrections without intermediate approval.
1. Propagation. One km, km/s, elapsed-second interface, explicit frame and origin. Reuse shared Memory and matched regression with event-excluded weights, least-squares drag and WGS72 SGP4. Handle signed drag, epoch gaps and exits. Verify development states against archived endpoints and preserve paired errors and invalids. No fictitious prefixes for fresh debris.
2. Breakup. Reuse the NASA-based size and area mixture and sample ejection speeds conditional on A/m. Account for residual mass, remove net impulse and cap kinetic energy. Calibrate a dispersion proxy on development observations, reserve a disjoint check subset and disclose selection and late tracking. Demonstrate common-time reconstruction on controlled observations, noise, conservation and step refinement. No real release inversion claims.
3. Conjunctions. Screen synchronized trajectories between samples, refine TCA and show thresholds and window restrictions. Keep geometric alerts separate from conditional risk. Reuse the joint covariance, STM, disk and finite-window Monte Carlo solver in SI units. Test crossing misses, invalid covariance, correlation and edge effects against independent controls. No operational probabilities.
4. Simulator. Local interactive orbital viewer, reproducible scenario settings, model and fragment selection, time playback, decay and spread, conjunction and risk details, export and scientific limitations. Distinguish tracked, synthetic and controlled encounters. Test interaction and layout in a browser.
5. Acceptance. Verify data separation, numerical convergence, deterministic replay, runtime, preservation of frozen files, full regression suite and end-to-end handoff from inputs to display. Record failures and bounded claims, fix implementation defects, preserve negative evidence.
Methods consulted: Johnson et al. NASA's new breakup model of EVOLVE 4.0 https://doi.org/10.1016/S0273-1177(01)00423-9 and https://amostech.com/TechnicalPapers/2008/Orbital_Debris/Stansbery.pdf . Screening and risk guidance https://www.nasa.gov/cara/step-1-conjunction-event-prediction/ and https://www.nasa.gov/cara/step-2-close-approach-risk-assessment/ .

## Integration checkpoint | engine, release and screening
- Added orbital_lab as an isolated application. Uses allowed development original/sync prefixes, event-excluded archived weights, SI Cartesian controlled releases and joint-covariance encounter fixtures. The R6.1 data and evaluator are not inputs. Four tracked model options, 60 s samples and longer-horizon diagnostics. Synthetic trajectories use J2 and rotating drag with an archived MSIS profile. Ejection law follows the collision branch in Johnson et al. with finite mass, zero relative momentum and energy constraint. No claim of fragment yield.
- First checks. Separate Cartesian truth and existing common-time solver recover 137.11 s for a 137 s release with 10 m noise on five in-domain fragments. First-epoch axis IQR expressed as tangential-speed equivalents split by hashed development ID, fit/check m/s Cosmos-1408 40.74/38.54, Fengyun 60.76/60.28, Iridium 27.26/23.78, Cosmos-2251 54.02/57.66. This is a selected-observation proxy, not velocity truth. Cubic Hermite screening on common clocks yields a 1 m miss at 103.25 s in the controlled crossing. Full validation pending.

## Integrated milestone acceptance

27 December 2026. Development integration complete. Launch from Z:\Major with `.\Start-OrbitLab.ps1`. See [usage and reproduction](OrbitLab-Guide.md), [validation outputs](results/integration-v1/validation/) and [full suite](results/integration-v1/pytest.log). This entry supersedes the earlier integration checklist and pending checks.

- [x] Engine. Shared-timescale Neural ODE remains the research candidate. Matched regression, fitted drag and SGP4 remain selectable. Replayed 4,945 synchronized development object-horizons across four models. Largest absolute discrepancy from stored errors was 0.000347 m across 19,780 comparisons. This measures implementation agreement only. Previous parent and horizon limitations remain in force.
- [x] Breakup and inverse. Constrained draws conserve mass including residual and remove net relative momentum. For 64 fragments, 1000 kg, 200 kJ and seeds 0–19 per parent, the energy cap bound 47/80 times. Median absolute check-IQR errors in equivalent m/s, same-budget prior to fitted, were Cosmos-1408 6.23 → 2.39, Fengyun 24.53 → 24.03, Iridium 12.46 → 3.48 and Cosmos-2251 22.27 → 21.41. Improved 31, worsened 2, tied 47. For spread.json the prior uses base_iqr × min(1, scale × sqrt(energy_budget_J / kinetic_J)). Preserve the constraint and poor fits. First tracking mixes selection and elapsed dynamics. Five synthetic fragments with known force assumptions and 0/10/50 m noise recovered a 137 s release within 0.001/0.111/0.554 s. Median 24 h errors were 0.029/268/1299 m. No real release or physical A/m identification established.
- [x] Conjunctions. Reducing spacing from 60 to 15 s retained the same tracked pair at 25 km and 21 synthetic pairs at 2 km. Maximum miss change 0.058 m and TCA change 0.034 s across these checks. All 12 NASA circular reference cases passed 0.001 relative tolerance. For 131,072 controlled samples, independent and correlated plane estimates 0.09333 and 0.05137 fell within the respective Monte Carlo 95% intervals. At a window edge, 0.39342 versus 0.29744 failed agreement. Preserve window warnings and finite-window evaluation. Cloud sensitivity uses assumed position errors and radius, with no calibrated catalogue probability.
- [x] Simulator. Tracked, breakup and encounter modes verified in Chrome with playback, model selection, focus, risk controls, reconstruction, edge warning, export and mobile layout checks. Screenshots in results/integration-v1. Warm single-thread tracked/breakup/encounter times including serialization 0.343/0.104/0.413 s. The 24 h low-altitude double-density stress run took 0.756 s with 13/64 invalid at end. Treat exits as model cutoffs.
- [x] Verification. 372 tests passed in 46.79 s. Deterministic scenario reruns. Halving synthetic step from 10 s to 5 s changed 3 h positions by at most 0.111 m with unchanged validity. Validation took 42.115 s. Verified 22 checksum entries and offline frozen lock cd775bd8c84145d8cc809d264854c0b402c19cc1decac9ce77334904fbdf222a. No new training or reserve access.

Stop here for this milestone. Preserve all negative findings. Consistent superiority over SGP4 remains open. Revisit physical breakup inference only with independent early observations or energy constraints, and operational risk only with credible covariance, size and outcome evidence. Keep R6.1 frozen, remaining validation events sealed, Review 1 parked and paper deadline 28 February 2027. No Git, paper, report or title changes.

## Partner reproduction handoff

Git publication authorized for two commits. Research snapshot 1ee7245 includes the R1–R6.1 code, selected derived tables, five-seed weights per fold and the matched comparison replay. The follow-up Orbit Lab commit adds a portable artificial tracking fixture, the archived development medians, fixed density profile, dispersion summaries, controlled scenarios, tests and guide. No raw catalogue archives, validation inputs or unlock receipts included.

Fresh index checkout using installed Python dependencies reproduced all six pooled and 42 subgroup summaries from 16,102 paired development rows. Full portable suite 338 passed, 35 skipped. All nine simulator tests passed both with and without development archives. Three frozen R6 tests require local inputs and skip explicitly when absent. This publication preserves the original evaluation and its negative findings. See [partner instructions](OrbitLab-Guide.md).

## Odyssey simulator redesign

User authorized the simulator rename, reference-based redesign and push. [Odyssey guide](Odyssey-Guide.md) · [Preview](examples/orbit_lab/odyssey.png). Launch with `.\Start-Odyssey.ps1`. The old launcher and Python module remain compatible. The supplied Odyssey.html remains intact. Reused its Natural Earth outlines and dotted globe design with one scrollable console, a skippable introduction, live two-body readouts, sliders, follow and next-object controls. Map restores the previous Earth texture. Retained the existing physics, data separation, controls, exports and portable fixtures. No change to the research title, R6.1 lock, validation status or scientific claims.

Acceptance complete. 373 tests passed in 49.60 s. Chrome desktop and mobile checks passed including all four propagators, follow, texture, slider synchronization, pass inspection, uncertainty, reconstruction, controlled encounter and JSON export. Browser checks now preserve earlier screenshots in separate timestamped directories.

## Odyssey | selected-object events

Implemented direct Breakup and Collision on a seeded intact satellite fleet and on tracked development or portable objects. The source model supplies the displayed parent state at the selected fractional clock. A reversible branch removes the target and propagates the other displayed bodies alongside the new packet. Automatic playback, 1× option, cloud inset and trails, Focus, replay, restoration, event exports and independent cloud trends are available. See [event instructions](Odyssey-Guide.md#trigger-an-event). Local changes only, no new Git authorization.

Assumptions and stopping point. Intact satellites are controlled fixtures. An injected projectile has equal speed and a user-selected velocity angle. Momentum includes the co-moving unresolved mass. Impact energy and the supplied cap jointly limit dispersion. The same cap can bind both actions and give identical RMS kicks despite different bulk velocities. Both events use a conditional collision prior. No inference of event probability, explosion physics, fragment yield or real object mass. New fragments have no tracking prefix and use Cartesian J2 plus rotating drag, with tracked TEME treated as approximately inertial. Screening excludes only sibling pairs for the first 600 s. One branch at a time. Live display plays a precomputed finite window.

Acceptance. A sub-sample continuity test exposed a small RK4 endpoint difference from inserting a fractional epoch. Recomputed the adjacent original endpoints on their original grid. 378 tests passed including event replay, momentum, energy, identity, time and mixed screening. Desktop and mobile Chrome workflow passed with fleet breakup, impact, tracked release, Focus, replay, restoration and existing labs. [Preview](results/odyssey-ui/1798397480875/live-breakup.png). R6.1 and reserves remain untouched.

## Odyssey | partner release of selected-object events

User authorized the Git push. Verified the portable checkout in an isolated Windows Python 3.11.9 environment installed from requirements-research.txt with no shared site packages, local .deps or private archive. Dependency check passed, 14 simulator tests passed and the matched analysis reproduced 16,102 paired errors and 42 subgroup summaries. Chrome passed the desktop and mobile workflow, including collision JSON checks for the selected target, its removal and the energy budget. [Fresh clone instructions](Odyssey-Guide.md#fresh-clone).

Model scope remains unchanged. Select Tracked cloud and Shared Neural ODE to run the trained predictor on portable artificial histories. Satellites and newborn fragments use numerical J2 and drag. Both event buttons use a conditional breakup generator. The Collision button assumes an impact. Only the separate controlled encounter and sensitivity workflows estimate probabilities under explicit uncertainty assumptions. No changes to frozen evidence or seals.

## Odyssey | integrated physical events and learned follow-up plan

Authorized local work only. Preserve legacy experiment artifacts, frozen validation and sealed reserves. No Git. Acceptance criteria for this phase
1. Use real trained shared-timescale ensembles after a causal simulated observation arc. Compare to SGP4 and numerical continuation with fit and domain diagnostics. Fail closed on early exit, inadequate fit or insufficient history. Keep immediate contacts on Cartesian dynamics.
2. Distinguish explosion from catastrophic and partial impact. Report expected 0.11–2 m yield separately from simulated sample, respect finite mass, momentum and energy, account for remnants. Preserve original fixed-count comparison scenarios.
3. Resolve first physical contact between modeled bodies, independent of the screening distance. Remove parents, propagate child clouds, re-screen survivors and descendants within explicit bounds. Verify near misses, timing, repeatability, second-generation contact and playback. Use a deliberately controlled crossing, never turn uncertain catalogue passes into observed impacts.
4. Run component, regression, browser and portable checks. Preserve negative findings and stop at experimentally demonstrated scope.

## Odyssey | integrated events accepted locally

28 December 2026. [Simulator instructions](Odyssey-Guide.md#automatic-contact-and-subsequent-clouds). All three workstreams implemented and tested within controlled scope. No Git updates. R6.1 frozen and remaining validation events sealed. Review 1 remains parked. Keep the 28 February 2027 deadline.

- [x] Conditional yield and dispersion. Explosion scale and size law, catastrophic versus partial impact, separate kick laws, capped sample, budget rejection, co-moving residual and partial-impact remnant. NASA ODQN 15(4) p.5 https://orbitaldebris.jsc.nasa.gov/newsletter/pdfs/odqnv15i4.pdf#page=5 and NASA overview https://ntrs.nasa.gov/api/citations/20120003286/downloads/20120003286.pdf#page=31. Explicit 11 cm–2 m band. Only the sampled subset and represented remnants interact. No empirical yield validation. Keep Breakup lab as the legacy fixed-count control.
- [x] Automatic controlled contacts. First hard-sphere entry on swept Hermite segments, independent of alert threshold, followed by parent removal, momentum-balanced release and renewed screening. Controlled two-stage fixture aims a third satellite at a seeded first-generation fragment. Seed 7, eight satellites, 48-fragment cap and one-hour window produced contacts at about 120 and 420 s, involving SAT-001/SAT-002 then SAT-003/G1-F-031. The first yield estimate was about 1,294, with 48 represented. A 50 m miss remained a miss and first-contact times varied by under 1e-5 s across 60, 23, 10 and 3 s sample grids on this fixture. Browser playback advances through nested segments. Stop at four automatic contacts or 256 active bodies. Omitted fragments, the first 600 s of sibling interaction and uncertain catalogue impacts are outside scope. No operational cascade inference.
- [x] Causal experimental Neural ODE follow-up. Eight simulated six-hour observation arcs ending days 1–8, independently fitted WGS72 mean elements and B*, no day-nine inputs. Compare minute trajectories of trained shared, regression, fitted physics, SGP4 and numerical continuation on the globe. This is an optional isolated forecast for newly simulated survivors. It does not replace numerical contact dynamics. [12-fragment diagnostic](results/odyssey-ui/followup-check-v1.json) used Breakup lab, seed 7. Three fragments exited before eight days. Nine survived. Day-nine median discrepancy in km from J2 and drag was 2.26 shared, 2.46 regression, 0.88 fitted physics and 2.64 SGP4. Shared won only 3/9 versus SGP4. All nine clipped inclination in both2009 and fengyun at this 53° geometry. Some drag features also clipped. Viewer now warns by feature. These data demonstrate software capability and distribution shift only.
- [x] [Full suite](results/odyssey-ui/complete-events-01.log) 387 passed. 23 portable simulator tests passed with isolated Python and no private archives. Main and portable Chrome workflows passed including auto transition through both contacts, no-contact control, forecast globe and return, prior workflows and export. [Second generation](results/odyssey-ui/1798398829137/second-generation.png) and [forecast](results/odyssey-ui/1798398829137/day-nine.png). No training needed. Keep physical-yield accuracy, operational risk, and consistent superiority over SGP4 open.

## Chat 5 Odyssey integration checkpoint

28 December 2026 · [Progress and reproducibility](progress/CHAT_05.md#odyssey-integration-checkpoint--28-december-2026). Latest authorized push 92a69ef. The advanced contact, yield and day-nine features remain local. No publication or Git action authorized here.

- [x] Save the integrated session, current test evidence and interpretation limits. Review existing simulators and a public current-satellite data path. Discussion only.
- [ ] Proposed independent check. Match two parent states, masses, units, frame and size band against ESA's breakup implementation. Compare expected yield, sample distributions and conservation before and after Odyssey constraints. Use GMAT for matched-force trajectory checks if needed. Replaying the same paths in STK is a visualization check.
- [ ] Proposed current-sky mode. Keep the public catalogue display isolated from research and seals. Begin with a small eligible selection, cache GP records, propagate at UTC and display epoch, freshness and errors. Verify against independent reference states, offline fallback and separation from training. Only simulate hypothetical impacts on explicit scenario copies. No public feed connected yet.

Keep R6.1 and remaining reserves closed, Review 1 parked and the paper deadline at 28 February 2027.

## Live Earth | approved local integration

Add a continuously moving UTC display from public active GP records, search and filters, sparse faint orbits and accessible pause/resume. Exclude protected families before persistence and propagation. Keep feed caches outside all research paths, reuse for at least two hours, surface stale and offline states. Branch from the selected epoch for a hypothetical event. Screen propagated neighbors and explicitly bound any modeled impacts by assumed sizes and masses. Test independent reference states, data isolation, clocks, event selection, contacts and offline behavior. No Git.

### Live Earth implementation and verification | 28 December 2026

- [x] Local Odyssey now has Live Earth, name and NORAD search, globe selection, group filters, UTC and accelerated rolling playback, sparse orbit lines, SVG pause/play and an animated looping seeded fleet. Guide updated.
- [x] Added isolated public GP snapshots, per-object element ages, SGP4 event initialization, optional forced satellite partner, catalogue screening and bounded automatic follow-on contacts. R6.1 unchanged, other validation events sealed. No Git changes published.
- [x] Verified 393 project tests and 29 simulator tests in an isolated Python environment (overlapping sets). See results/odyssey-ui/earth-full-01.log and .repro-odyssey-events/earth-portable.log. Chrome desktop and mobile checks passed in results/odyssey-ui/live-1798437425485 and results/odyssey-ui/1798437476497. The former exercised automatic fleet motion, pause, UTC, window rollover, filters, export, breakup, forced collision and restoration. The latter covered the original workflows including a controlled two-generation cascade.
- [ ] Monitor one intermittent failed Fengyun SGP4 request during concurrent browser tests. Direct retry returned HTTP 200 and the full individual browser rerun passed. Cause unconfirmed. No operational or concurrency guarantee.

### Live Earth Git release | 28 December 2026

Authorized sharing of the simulator, portable tests and setup instructions through main. Keep public catalogue caches, local notes, environment files and research archives out of Git. Online hosting remains a separate decision.

### Private cloud preparation | 28 December 2026

- [x] Prepared the portable CPU Basic Docker bundle and local uploader in deploy/odyssey. Shared calculation dispatch preserves the local endpoints. The hosted entry point rejects an archive-backed environment. Upload uses an explicit manifest, with no raw catalogues or research archives.
- [x] 31 simulator tests passed in the portable bundle and 31 in the development workspace. Local Waitress desktop and mobile Chrome workflows passed using the recent public cache. Simulated upload checks verified private CPU Basic selection and refusal of public or upgraded targets.
- [ ] Await team organization and private credential entry. Verify Linux build, anonymous denial, authenticated navigation, live CelesTrak refresh, simulation and export after deployment. No cloud URL verified. No Git update for hosting.

### Hosting correction and private demo | 28 December 2026

Hugging Face rejected free organization Docker creation twice with HTTP 402 before upload. The current creation policy also requires PRO for a personal Docker Space. Retired the old uploader. No card verification or paid service authorized.

- [x] Built and tested the Streamlit component with the existing portable backend. 29 portable tests and both local Chrome workflows passed including mobile, two-stage contacts, trained forecast, reconstruction, export and Live Earth from the public cache.
- [x] Authorized separate private repo AyushZero/odyssey-demo, main df755fb179faa67579861037964a52c1a78133fe. Checked private visibility before and after push. Original remote untouched.
- [ ] Account owner to deploy via Streamlit Community Cloud from streamlit_app.py, advanced Python 3.11, private. Verify actual cloud build, signed-out access denial, memory, fresh CelesTrak requests and sharing. No hosted URL yet.

### Streamlit URL check
- [x] User provided https://odysseydemo.streamlit.app/. A clean Chrome session reached Streamlit's sign-in / access-denied page. The private GitHub repository has no reported build checks or deployments.
- [ ] Verify authenticated startup, remote catalogue refresh and interactive events. Signed-out access denial alone cannot confirm a successful build. See deploy/odyssey/verify-cloud.cjs for the local interactive check.

### Hosted signed-out retry
The app at https://odysseydemo.streamlit.app/ now opens without sign-in. Verified seeded fleet, SAT-001 breakup and collision (64 fragments each) and both restores in hosted Chrome. Live Earth failed in two sessions with “Check scenario inputs or catalogue availability.” The server suppresses the upstream error and throttles retries for two hours. These are two UI observations, not independent upstream attempts. Check the first catalogue request in cloud logs or add sanitized feed diagnostics before inferring a cause. No change to visibility or deployment.

### Live Earth recovery | 28 December 2026

- [x] Pushed only to AyushZero/odyssey-demo (private). 0dbc930 added a checked public GP snapshot and owner IDs, offline fallback, provenance, dated replay and tests. 396f5c4 restored Python file watching and improved failure handling. The initial deployment served the new frontend with the previous error. Rebuild and signed-out retesting required.
- [x] Portable suite passed 31 tests including offline cold start, recovery, corrupt cache, pinned source and six-day replay boundary. Live Earth passed on https://odysseydemo.streamlit.app/ in a signed-out Chrome session. Tested moving globe, clock rollover, search and groups, export, breakup, partner collision, undo and narrow viewport. Evidence in results/odyssey-ui/live-1798440527134.
- [ ] Check the primary GP refresh again after the two-hour request cooldown. The app displayed "retry deferred". The observed backup fetched at 2026-12-28 05:46 UTC had 16,981 records. After six days without fresh data the clock moves to historical replay. No claim of successful cloud refresh yet.
- [x] 396f5c4 hosted Satellite Lab regression passed end to end in results/odyssey-ui/1798440849445. All 18 instrumented requests returned 200 including reconstruction, sensitivity, forecast and both controlled risk cases. Covered two-generation contact, miss control, model comparisons, map, forecast globe, export and mobile. Two prior runs timed out at reconstruction and then encounter. Cause unconfirmed. Keep cloud session stability under observation.

## Research restart | finite-window conjunction probability | 28 December 2026

Odyssey is parked. Prioritize the known truncated-window error over further propagator tuning. No changes to frozen R6.1, reserves, prior models, archives, Git, manuscript, reports or title. Review 1 parked. Paper deadline 28 February 2027.

1. Implement a standalone finite-window probability for a Gaussian relative position at nominal closest approach with fixed relative velocity, including both spherical ends. Transport the full joint state covariance. Verify limiting identities, order/rotation/time reversal, correlation and integration convergence. Require absolute agreement within 1e-8 on analytic controls. Refuse unresolved integrals.
2. Pair a local straight-segment hit with each existing nonlinear two-body sample. Estimate the signed disagreement and give conservative sampling intervals. Keep the direct estimate and reject unsupported inputs. Verify direct counts against legacy fixtures, with an independent closest-distance check.
3. Freeze before runs. Existing independent, correlated and edge inputs, plus final-edge, outside, oblique correlated, rare and increased velocity-error cases. Compare 32768 paired draws with disjoint 262144-draw reference streams. Compare analytic control and corrected estimates separately. Screen disagreements using simultaneous exact binomial bounds, report all including inconclusive cases. Record repeatable runtimes, seeds, input hashes and failures. Require edge bias reduced by at least 90 percent and no resolved reference conflicts. Seek at least 2x narrower interval on all three original cases at equal draws. No tuning to rescue a failure.
4. Stop at validated controlled scope. Preserve adverse results. Decide next between full-cloud survival scoring and breakup physics comparison from existing evidence. No operational calibration, new training or simulator work in this phase. CPU only, short runs.

### Precision follow-up | after first pass, no retuning

All primary gates passed once. Rare-case width ratio only 1.29 with 2 direct hits. Repeat the eight fixed cases on 16 new seeds each at 32768 draws, retain all intervals and compare paired vs direct wall time including nominal solve after JIT warm-up. Record median and minimum width ratios, disagreement counts and spread of point estimates. Show if direct is tighter. Do not use the same finite-sample reference to estimate repeated coverage. No new cases or learned parameters.

## Research restart results | 28 December 2026

- [x] Implemented [window probability](research/window_risk.py), [controlled benchmark](research/window_benchmark.py) and [repeat diagnostic](research/window_repeat.py). Primary [gates](results/window-risk-v1/gates.json) all passed. Preserved direct simulation and all prior results. No Odyssey dependency. No new training.
- [x] Edge 39.3423% plane to 29.6980% paired vs 29.7539% reference. Same draw count yields narrower intervals on all original cases across all 16 repeats. Rare-case gain unstable. Retain direct sampling and uncertainty reporting. No calibrated catalogue Pc claim.
- [x] [Population bounds](results/cloud-count-v1/bounds.csv) for 96 development cells. The R4 decay variant overpredicts day-180 Cosmos-1408 remaining count by 427–439 original and 44–51 synchronized, conditional on catalogue labels and 100 km cutoff. This result belongs to the R4 comparator, not the final shared propagator. The cohorts and dates differ.
- [ ] Next priority, separate issue-time forcing and cohort selection effects on differential decay. Reproduce the full-cohort status tables from development-only inputs. Compare archived and final propagators on common IDs, record differing absolute epochs and missing statuses, audit exits independently. Add historical realized atmosphere only as a diagnostic upper-information control. Do not fit corrections on test outcomes. Stop if dates or availability prevent attribution. Keep unknowns bounded. Before promoting any new model require fewer missed exits without worse false exits, check position errors against unchanged SGP4, shared and regression controls and retain all failures.
- [ ] Then check breakup sampling against an independent implementation using matched energy, yield and size cutoffs. Keep physical inversion pending independent early observations. Revisit propagator training only with an identified correctable defect. Keep simulator and Review 1 parked. No Git, manuscript, reports or title changes.

Reproduce in fresh output directories with PYTHONPATH=.deps and OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS set to 1. Run python -m research.window_benchmark --out results/window-risk-replay-01 then python -m research.window_repeat --out results/window-repeat-replay-01 and python -m research.cloud_count_bounds --out results/cloud-count-replay-01/bounds.csv. Python 3.11.9. [Input and output hashes](results/cloud-count-v1/receipt.json).
Verification complete. 408 tests passed in 36.15 s, 35 hashes checked. See results/cloud-count-v1/pytest.log and results/cloud-count-v1/receipt.json.

## D1–D3 | Differential decay and Cosmos-1408 | 28 December 2026

User authorized core research. No Odyssey, Git, manuscript, title, report, Review 1 or sealed data work. Use only frozen development panels under cloud-bridge-v1, their R3 cache, R4 summaries, model weights, attribution and archived development forcing. Version outputs in new directories. Do not confuse R4 decay with final shared. No optimization on the Cosmos-1408 outcomes.
1. D1 reproduce all 96 R4 cells including censored statuses and perigee bands. Compare shared, regression, fitted constant, SGP4 and R3 controls on the same nominal 30/90/180 days from issue. Preserve SGP4 error codes separately from physical proxy crossings. Partition by common IDs, issue-only cohorts, matched and unmatched, compare common calendar endpoints and horizon effects. Preserve clock and label uncertainty.
2. D2 independently recompute the 100 km mean perigee threshold. Hold the five frozen fold networks, inferred parameters and correction drivers fixed. Factorial comparison of projected versus retrospective daily density, and relaxation of total drag versus relaxation of the multiplicative initial residual. Instantaneous physical forcing and flat atmosphere as controls. Realized weather is a sensitivity test only. Check grid refinement. Prioritize Cosmos-1408 then all parents for causal controls. No more than short CPU runs.
3. D3 primary candidate uses projected atmosphere and multiplicative relaxation, separate survival output. Keep positions unchanged. Require fewer known missed exits without additional false exits versus R4 decay per Cosmos panel at 180 days, no aggregate known error deterioration across other parents and check 30/90 days. Report differences in survivor composition, observed position losses if used as a hard cutoff and grid disagreements. Reject promotion if gates fail, do not select variants by held-event scores. Retain diagnostics and identify concrete remaining data or model gaps.
4. Continue to independent breakup verification after closing D1–D3. Retain original objectives and 28 February 2027 paper boundary.

### D3 evidence-triggered extension

The independent kernel matches all R4 decay exit flags. Multiplicative memory fails the false-exit gate (2 to 9 original, 5 to 55 sync at day 180). Realized weather changes original exits 581 to 737 and sync 638 to 636. Test one external archived forecast, NASA Marshall MSAFE 13-month smoothed 50th percentile F10.7 and Ap from the prior calendar month. Use daily MSIS with the smooth flux as both solar inputs, monthly median Ap, same quadrature and learned correction drivers. Hold weights fixed for baseline and factor. No percentile/lag selection, no fitting. Require the same exit gates and preserve publication timing limitations. This cannot establish actual operational availability. Also quantify earlier failure warnings from the disagreement between projected absolute and factor memory, without censoring positions.

### D1–D3 results and breakup verification gate

- Completed the decay investigation on the four development parents. Reproduced 432 R4 rows, including band breakdowns, and 16,102 matched position errors for each of shared and regression within 0.001 km. Results in results/decay-audit-v3. First audit stopped on a mixed history for 49585. Keep the observation, mask the unsupported fitted result. Three unresolved SGP4 errors on original Cosmos-1408 at 180 d. Excluding all mixed launch prefixes changes shared misses from 843 to 842 on the paired set. Preserve all attempts.
- Day 180, paired original Cosmos-1408, n=1,654. Shared misses/false exits 843/0, SGP4 538/5, R4 decay 429/2. Sync n=1,124 gives 476/0, 137/6 and 50/5. Original 1,008 earlier, 638 later, 12 uncertain across all 1,658. 291 of 429 R4 misses begin at 400–450 km perigee. All 588 original GP matches exclude earlier labels. Shared median 9,883 km vs SGP4 9,462 km. No day-180 phase recovery demonstrated. GP errors use actual target epochs. Survival uses nominal issue plus horizon and a 100 km mean-perigee proxy. Shared, regression and fitted use endpoint, SGP4 daily samples or code 6, R4 integrated crossing. None is physical reentry truth.
- 1,110 common objects, 548 original only and 14 synchronized only. Median issue shift 61.4 days. 1,084 supported same-endpoint pairs, 543 earlier, 529 later, 12 uncertain. Median updated lead 117.5 days. R4 fine-grid misses/false exits 369/0 to 86/1 after reissue. Relative memory 254/0 to 10/33. Refresh combines shorter lead, updated prefix and new weather. This is a development sensitivity result.
- Reject replacement. In results/decay-physics-v1 relative memory cuts 429/2 to 286/9 and 50/5 to 9/55, costing false exits in both panels. Other-parent known errors 85 to 73 across horizons. Original 30/90 misses 104/353 to 36/208 with false exits 1/0 to 3/10. Synchronized 123/120 to 19/20 with 0/0 to 3/17. Retrospective density alone gives 273/2 and 52/5. With relative memory 121/10 and 11/36. Increasing drag feedback and weather both matter and do not fully explain the deficit. Grid doubling changes 0 absolute and 8 relative flags across 25,365 rows.
- NASA MSAFE archive, 33 prior-month vintages in results/decay-msafe-v1 with URL and hash manifest. results/decay-weather-v1 gives 380/1 and 113/0 under absolute memory, 212/3 and 38/6 under relative. Other-parent known errors 89 and 76 respectively. Neither passes. Smooth monthly inputs cannot resolve storms. Publication timestamps unverified. No variant selection or retraining.
- Implemented research.decay_watch.assess from prefix and trailing drivers only. Replayed all 25,365 quarter-day grid decisions for both formulations without targets. Relative-only warnings at 180 days include 143 earlier of 150 original, 41 earlier of 96 sync (52 later, 3 unknown). Do not treat warning as calibrated or automatic removal. Hard masking shared at nominal factor crossings would penalize 56/398 synchronized matches and add 1,566 km mean error with the 20,000 km invalid loss. results/decay-findings-v1 has all denominators, bounds, matched position stress, gates and calendar results. No change to positions or frozen models.
- Next check the spacecraft branch against Stansbery et al. (2008) pp. 3–4 and ESA NASA-breakup-model-cpp ddd96572eb54a7a6402f9279adfdc96e4f8d36f7. Source-level comparison only. Test size and conditional A/m CDF, ejection law, resolved yield and matching mass, momentum and energy constraints on fixed synthetic fixtures. Separate distribution mixtures from weighted draws, and raw laws from constrained releases. No physical calibration from synthetic agreement.

### Geometry, breakup verification and completion

- [x] research.decay_geometry on archived GP matches valid for both methods. Exact sum-of-squares split into projected radius difference, cross-track displacement and in-plane chord. Day-180 original Cosmos n=587, shared/SGP4 median absolute wrapped angles 92.48/86.93 deg and synchronized n=396 92.93/80.95 deg. In-plane term exceeds 99.9% of squared error in each. Shared original 30 to 90 to 180 circular resultant 0.509/0.020/0.027. Timing dispersion dominates. This geometric decomposition does not identify unwrapped revolution count or the cause of phase error. At initial mean perigee >=700 km day-180 median positions favor shared 1514 vs 1820 km and 1592 vs 1839 km, with angle errors 12.01 vs 14.48 deg and 12.56 vs 14.61 deg. Different parents and observing conditions confound altitude. Development evidence only.
- [x] research.breakup_check. [Published spacecraft equations](https://amostech.com/TechnicalPapers/2008/Orbital_Debris/Stansbery.pdf) pp. 3–4 mix probability densities. [ESA source](https://github.com/esa/NASA-breakup-model-cpp/blob/ddd96572eb54a7a6402f9279adfdc96e4f8d36f7/src/breakupModel/simulation/Breakup.cpp#L149-L153) weights separate normal draws. Independent Python equations with identical project budgets, no compiled ESA run. Keep the published mixture. Raw 100,000 conditional CDF distance 0.00153 vs 0.17482 weighted. 512 seeds per synthetic case, 0.11–2 m, 1 MJ, 1,000 kg target, explosion or 1 kg at 5 km/s or 10 kg at 10 km/s. All 4,608 constrained comparisons conserved momentum and respected budgets. Catastrophic low A/m (<0.02 m²/kg) fraction 10.60% project vs 0.69% weighted. Paper implementation agrees within the preset numerical checks. Partial effective yield mass as an additional mass cap is a study assumption. Count truncation and energy scaling change the physical interpretation.
- [x] Added standalone research.resolved_breakup.resolved with explicit full rounded band count or failure, centre-of-mass budget bound for collisions, unresolved mass retained and no automatic thinning. All 1,536 controlled cases succeeded. Mean resolved counts catastrophic 256 to 775, partial 46.69 to 48, explosion unchanged 203. Catastrophic mean resolved mass 389 to 892 kg and average within-release median speed 58.49 to 32.03 m/s. Conditional full band only. Neither yield validation nor an observed breakup inversion. No simulator changes.
- [x] Prefix replay with additional ID and epoch validation matched identically (decay-watch-v2 vs v1, SHA-256). All 176,825 prefix epochs within 2 microseconds of supplied times. Full tests 418 passed, results/decay-findings-v1/pytest.log. Geometry independently checked against archived errors and squared residual identity. Keep all frozen outputs and negatives.
- [ ] Remaining scientific boundary. Do not train a larger network based on these results. A defensible next change would be assimilation of fresh GP observations with an explicit reissue cadence and matched SGP4 access, distinct from the original long-horizon task. Keep fixed-horizon forecasting as the primary objective. Require independent early tracking or material and energy evidence before physical breakup reconstruction. No promotion, simulator integration, further validation access or retraining on these development outcomes.

Reproduction from existing development archives, with .deps on PYTHONPATH and one CPU thread. Use unused output directories in a separate reproduction workspace. Modules run with python -m research.NAME and --out results/DIR. In order, decay_audit → decay-audit-v3, decay_experiment → decay-physics-v1, decay_msafe_fetch → decay-msafe-v1 with --audit results/decay-audit-v3, decay_msafe → decay-weather-v1 with --source results/decay-msafe-v1, decay_watch → decay-watch-v1, decay_findings → decay-findings-v1, decay_geometry → decay-geometry-v1 with --audit results/decay-audit-v3, breakup_check → breakup-check-v1, resolved_breakup → resolved-breakup-v1. Use the archived NASA inputs for exact replay. ESA excerpts and NASA study in results/breakup-ref-v1 are provenance only.

Reproduction check. decay-findings-v2 reproduced the four v1 data files byte for byte with the historical v2 audit comparison made optional for clean runs. Use results/decay-breakup-sha256.csv for all 82 evidence files. Disregard the incomplete decay-findings-v2-manifest.csv from a wildcard that included its own output.

### Periodic updates | protocol before scoring

Keep uninterrupted 30/90/180-day scores primary, with separate development-only rolling reissues. Same frozen original and sync matched GP epochs, all four parents, three held-family fits. Weekly primary and 30-day comparator. Updates at integer cadence multiples strictly before the nominal horizon, never on the target day. Rebuild both forecasts from the latest eligible near-Earth GP and trailing 7–14 days of observations. Carry last usable forecast on gaps. Include an unrestricted latest-element SGP4 check when the shared prefix is insufficient. No forecast outcome used to decide eligibility. Daily publication timestamps unavailable, so treat epochs as availability proxies and repeat weekly with a one-day embargo on new elements. Always preserve the initial frozen prefix for fallback. Log mismatches, common anchors, effective lead and missing targets. Reproduce archived shared, regression and SGP4 fixed scores first. Use 20,000 km failure penalty, paired medians, p90, win fractions and fragment bootstrap within panel. No pooling of panels as independent events. A refresh gain alone cannot establish model superiority. Require lower median than equally refreshed SGP4 across both Cosmos panels at 180 days, no worse p90 or invalid count and check other parents, lag and matched regression. No retraining, event access, simulator or Git changes.

### Update replay diagnostic decision

Weekly Cosmos performance changes sign by epoch. Synchronized day 180 shared median 53.47 km, SGP4 30.91 km and regression 19.85 km. Shared signed phase median −0.446 degrees vs +0.078 for regression. Synchronized day 90 shared instead wins. As a bounded explanation, decompose the shared minus regression secular phase difference at all six Cosmos weekly clocks by swapping initial drag, equilibrium and timescale in all orders. Hold prefixes and target clocks fixed. Use counterfactuals for attribution only, never select an arm for deployment. Check other parents and preserve the fixed protocol. Check duplicate sensitivity by dropping conflicting raw epochs from refresh inputs only.

### Initial-rate control | single ablation before scoring

Across weekly Cosmos clocks, 96.3–99.1% of summed absolute Shapley contributions to the shared versus regression mean-anomaly difference are from initial drag. This is an inter-model contrast, not attribution of true errors. Test one natural control with the learned initial multiplicative correction set to identity (retain recent prefix estimate, equilibrium and timescale unchanged). No tuning. Compare on all weekly and uninterrupted clocks. Stop after this control. Require both Cosmos weekly day-180 medians and p90 to improve against shared and SGP4, no additional invalids, no fixed 180-day median or p90 degradation in any parent/panel against shared, and inspect 30/90 separately. No automatic promotion or new fit.

### Periodic observation replay | completed development results

- [x] research.periodic_replay and research.periodic_summary. 16,102 GP matches from 25,365 object-horizons. Original references at actual matched epochs and sync references mapped to the nominal clock with the archived target element within six hours. Initial forecasts reproduced for shared, matched regression and SGP4 within 0.001 km. Original and sync Cosmos day 180 have 588/1,658 and 398/1,124 matched. All 1,008 and 682 earlier decays respectively are missing from those comparisons. No cloud survival conclusion from these medians.
- [x] Fixed first, then weekly, weekly with one-day delay and every 30 days. Month cadence has no update at day 30. 16,084 matches had at least one weekly update. 108 cases offered a later element to unrestricted SGP4. Both SGP4 comparisons give 9/24 weekly median wins for shared. Weekly shared beats regression in 10/24 and SGP4 p90 in 4/24. Weekly shared has one invalid vs zero SGP4. Weekly shared beats its uninterrupted median in 24/24 cells. These cells overlap across IDs and dates. This measures shortening forecast lead with observation updates, separate from the primary uninterrupted experiment.
- [x] Day 180 Cosmos weekly original median lead 5.33 d, median km shared 66.13, SGP4 72.92, regression 63.10. Shared minus SGP4 median difference paired bootstrap 95% interval −14.76 to +6.24 km. p90 shared 595 vs SGP4 512. One-day lag 103.53 vs 100.90. Sync lead 5.16 d, medians 53.47, 30.91 and 19.85, interval +16.10 to +34.37 km vs SGP4. p90 409 vs 194. Lag 141.23 vs 111.57. At 90 d sync shared instead wins 39 vs 87 km. Failed both median and tail gates. Within-panel bootstrap resamples fragments, 1,000 paired draws. Common weather and GP systematic errors are outside these intervals. No operational or unseen-event claim.
- [x] Keep periodic-v1 and v2 partial attempts. v1 exposed a code-zero SGP4 divergence of 42,850,429,718 km for 31859 at 90 d. CSV epoch rounding mattered there. Replayed with archived split JD and retained the extreme as a reported code-zero data point. v2 caught the difference between sync element epoch and common evaluation time. Corrected and verified in periodic-v3. Annual development inputs restricted to frozen member IDs, dates and launch codes. 1,294,211 eligible unique epochs, 109 identity rejects and one deep-space reject. Of 175,873 duplicates, 470 potential dynamics conflicts across 464 epochs. Primary keeps first as in archive. Dropping those epochs from refresh inputs retained 9/24 wins and identical primary weekly Cosmos day-180 medians. Largest shared median sensitivity 16.35 km at sync Cosmos monthly day 90. Fixed histories and references untouched. See results/periodic-stats-v1 and periodic-clean-stats-v1.

### Periodic replay closure and next research decision

research.periodic_phase verified both frozen predictions and decomposed unwrapped secular mean anomaly differences exactly over all parameter orders. Initial rate contributes 97.51% original and 97.45% sync at Cosmos day 180 weekly, vs 57.69% and 64.76% uninterrupted, with equilibrium contributing 33.55% and 29.40% uninterrupted. Fractions normalize summed absolute parameter contributions. They are not shares of prediction error. Results in periodic-phase-v1 and periodic-phase-v2.

Removing the learned initial correction yields lower uninterrupted median than SGP4 in 19/24 development cells vs 16/24 shared, and lower weekly median in 13/24 vs 9/24. But both uninterrupted Cosmos 180 medians worsen to 9961 and 9936 km from 9883 and 9875 km. Weekly original 66.13 to 70.16 and sync 53.47 to 53.17. Uninterrupted 180 p90 worsens on five of eight cells. Reject replacement. Descriptive counts include correlated cells and do not establish generalization. Keep this ablation as a benchmark for any later architecture proposal. No evidence supporting a timescale-only refit. All 424 tests passed. No long run needed.

Replay in a fresh output location with .deps on PYTHONPATH and single-threaded CPU. python -m research.periodic_replay --out results/periodic-v3 then python -m research.periodic_summary --source results/periodic-v3 --out results/periodic-stats-v1 and python -m research.periodic_phase --source results/periodic-v3 --out results/periodic-phase-v2. Repeat replay with --drop-conflicts --out results/periodic-clean-v1 and summarize that directory separately. All output directories must be new.

Close the periodic comparison. Retain the uninterrupted objective and weekly reissue as separate experimental capability. Before changing architecture, prioritize independent evidence for drag evolution or early state errors and define a training-only acceptance rule. No variant selection on these outcomes, no new event access. R6.1 frozen. Physical inversion and operational covariance calibration still require independent observations.

### Drag estimation and evolution | bounded development protocol

The learned initial multiplier cannot restore a positive rate when the GP-based anchor is zero. The asymptote is constrained between two historical estimates. Test an interpretable alternative in the same analytic propagator. Keep existing weights, controls, frozen R6.1 and all reserves untouched. Use original prefixes only for fitting, with Fengyun, combined 2009 and Cosmos-1408 as mutually exclusive families. Exclude all held IDs across panels. Use only historical elements at inference. Separate B* latest and median, median un-Kozai mean-motion slope and backward phase curvature inferred from the prefix with ambiguity rejection. Estimate nonnegative mixtures for initial and equilibrium rates using direct mean-motion change and unwrapped phase from the existing cloud-winding-v2 endpoint labels. Fit a robust relative loss balanced by family and horizon. Use the existing 15-day reference relaxation time. Compare against one constant mixture and frozen shared, regression and neutral controls. No test-based choice of weights or timescale. Within each training pair require lower average direct loss on each reciprocal family transfer than constant to support two-rate complexity. Keep failures visible.

Score short and long effective-rate errors separately on 1/3/7/14 and 30/90/180 days, position errors on uninterrupted and weekly reissues, nominal exit mistakes and surviving GP coverage. Primary gate requires improved 180-day median and no worse p90 against shared across all eight parent/panel cells, no additional invalid or known false exits, and Cosmos improvement vs SGP4 on both panels. Inspect paired uncertainty and weather/phase residuals before interpretation. Treat all as development. Stop after this comparison and a targeted failure diagnostic. No deployment, simulator, validation, Git, manuscript or title changes.

### Drag evolution | prespecified failure diagnostic

The dynamic mixture improves 7 of 8 day-180 medians vs shared but fails original Cosmos. Effective C from mean motion exceeds every available prefix estimate in 567/588 original Cosmos matches. A convex mixture with exponential memory cannot leave that range. Test one fixed-geometry forcing diagnostic across the four parents. Multiply the new dynamic rate curve by the ratio of daily orbit-averaged MSIS drag proxy to its trailing seven completed days at the prefix geometry, using archived previous-month MSAFE, existing projected weather and retrospective daily drivers separately. Compare direct n and integrated phase errors at matched GP epochs and matched position errors. Preserve fixed nominal exit and validity checks. Retrospective is diagnostic only. No refit or forecast-vintage selection. Verify constant ratio recovers analytic moments and guard weather indexing. Stop after separating evidence for forcing error and a frozen-geometry limitation.

### Evidence-triggered input correction

The only new known false exit, Cosmos 49625 at day 30, has a 12.307-day gap between a 14.289 rev/day element and the next 15.582 rev/day element, with inclination jumping 0.815 degrees. Same launch code. Only the isolated early element qualifies for the three-day motion baseline. It implies C=0.001989/day vs latest GP 0.000085/day. Phase already rejects the gap. Preserve v2 and forcing-v1 as failures. Apply the existing prefix cycle continuity test to both three-day slope estimates, retaining median fallback and all IDs. No change to the fixed controls, loss, memory, horizons or gates. Rerun the corrected study and document any regressions. This is a post hoc development input quality correction, not independent validation.

### Drag estimation and evolution | completed development milestone

- [x] Added research.drag_rates.forecast for saved held-family benchmarks only. Rates are empirical GP proxies in inverse days. Convex weights for start and asymptote fit separately within the same robust objective, 15 d relaxation, no per-event inference tuning. Balanced original family × horizon supervision from consistent motion and available unwrapped phase, smooth absolute loss with width 0.05, scaled by prefix median rate plus 1e−7/day. Curvature uses backward mean argument of latitude and ambiguity checks. Unavailable historical slope falls back to median GP. The original shared start is zero in 257 prefixes. Motion and curvature lack a continuous three-day baseline in 216 corrected prefixes. Do not interpret fitted rates as physical A/m.
- [x] Retained drag-rates-v1 interrupted by a verification column collision. Corrected the join in v2, retained all v2 results, drag-forcing-v1 and drag-stats-v1. v2 dynamic beat shared in seven of eight 180-day median comparisons but introduced one false exit. The corrected version v3 changes the motion estimate or its availability for 285 of 8,455 prefixes and refits under the identical loss. 49625 no longer exits prematurely. Actual matched error remains 11,324 km vs shared 2,280 km. Retain this limitation. No changes to frozen controls.
- [x] Final results in results/drag-rates-v3, drag-forcing-v2, drag-stats-v2 and drag-verify-v1. Five of six reciprocal training transfers favor two rates. Training on combined 2009 and transferring to Cosmos fails (0.7467 vs constant 0.7357). Cross-family weights change substantially. Each fold excludes all held IDs. On uninterrupted days 30/90/180 dynamic beats shared median in 17/24 cells, regression in 17 and SGP4 in 16. Weekly comparisons 12/24, 13/24 and 8/24. Primary fixed day 180 improves all eight shared medians and beats SGP4 in six. All eight 1,000-draw within-cell paired bootstrap 95% intervals for median difference vs shared span zero. Six p90s worsen. These overlapping cells are not independent replicates. No promotion.
- [x] Cosmos 180-day original and sync dynamic medians 9660 and 9536 km, shared 9883 and 9875, SGP4 9462 and 8934. Known missed 100 km proxy exits dynamic 845/475 vs shared 843/476 with zero false exits. Across all long-horizon cells 2684 vs 2683 misses. Fixed and weekly targets unchanged. Scores conditioned on availability of a GP match cannot establish whole-population performance.
- [x] Failure mechanism. Corrected rates imply 566/586 consistent matched original Cosmos 180-day average motion changes exceed every component of the convex mixture. Sync 141/398. Among 388 common IDs it is 383 vs 138, still different epochs. Earlier 567/588 figure used unfiltered motion labels and v2 inputs. For 533/567 original and 242/395 sync resolved arcs, even the closest rate in that interval cannot reproduce unwrapped mean argument of latitude within a quarter turn under this secular map. This is an analytic feasibility bound for this family, not a bound on wrapped Cartesian error or all propagators.
- [x] Exact daily exposure integrals with fixed geometry reproduced identity positions, motion, phase and exits. Historical monthly MSAFE lifts original median predicted/positive observed motion-rate ratio from 0.368 to 0.457 but lowers sync 0.954 to 0.698. With hindsight 0.578/0.932. Original phase MAE measured as median absolute turns 5.923 dynamic, 4.921 MSAFE, 3.416 retrospective. Sync 1.584, 3.320, 1.664. Historical forcing alone cannot resolve the error. No causal attribution to physical density from GP observations alone.
- [x] 38,503 matched fixed rows including short horizons, replayed 16,102 archived long-horizon controls and weekly shared/regression. Independently reloaded v3 from prefixes without targets on all 4,734 day-180 cases, max discrepancy below 1.4e−8 km. Full suite 428 passed. No long job. Reproduce under fresh result names using python -m research.drag_study --out results/drag-rates-v3, python -m research.drag_forcing --source results/drag-rates-v3 --out results/drag-forcing-v2, python -m research.drag_summary --source results/drag-rates-v3 --weather results/drag-forcing-v2 --out results/drag-stats-v2 and python -m research.drag_verify --source results/drag-rates-v3 --out results/drag-verify-v1. Use --legacy-motion on drag_study only for v2 reproduction.
- [ ] Next scientific decision concerns a different evolution law able to leave the prefix rate range. Do not spend another fit on reweighting the same basis. Require geometry-dependent forcing evaluated against direct motion and phase plus position and survival, retaining the prior negative R4 feedback results and identical clocks. Independent density or early state evidence is needed for physical identification. Keep uninterrupted forecasting primary, R6.1 frozen, other events sealed, Review 1 and Odyssey parked. No Git, title, manuscript or reports changed.

### Geometry-dependent drag | protocol before evaluation

Long-horizon uninterrupted predictions remain primary. Development archive only, all four parent populations, both panel clocks, 30/90/180 days with 1/3/7/14-day safety checks. Freeze the corrected drag-rates-v3 weights, all established shared, regression, SGP4, fixed-geometry results, and R6.1. No tuning or new event access. No Git, simulator, paper, report or title work.

Use the corrected prefix rate C(t) and propagate log semimajor axis, eccentricity, mean motion and secular angles together. Primary geometry model scales C by instantaneous orbit-averaged MSIS forcing divided by the same day's forcing at initial geometry. This isolates altitude/eccentricity feedback without assuming a forecast of the absolute density change. Use only the trailing-history projected profiles. Compare a matched frozen-geometry rate control with the same angular and eccentricity equations. Factorial comparison with weather evolution using the existing trailing-seven-day denominator, including frozen geometry. Retrospective weather is an explanation-only control. Hold inclination fixed and use existing mean-element approximation for precession. No claim of independently measured fragment area, real reentry or validated weather.

Evaluate all GP position matches with 20,000 km invalid penalty, direct motion and unwrapped phase on paired valid arcs plus explicit losses, and full-cohort 100 km threshold misses, false exits and unknowns. Compare identical clocks against drag-rates-v3, shared and SGP4. Require fewer known Cosmos misses without more false exits on both panels and no more invalid matches. Require better day-180 median and nonworse p90 vs corrected fixed model across all eight parent/panel cells, both Cosmos medians better than SGP4, and check earlier horizons. Diagnose starting-rate sensitivity and lost observations. Verify numerical convergence, no future drivers, analytic limits and reproducibility from prefixes. No replacement on partial wins. Stop after isolating the physical effect and any demonstrated implementation defect.

### Geometry sensitivity | continuation

The primary run finished all six arms and saved 38,503 positions, 38,503 GP rate labels and 25,365 nominal exit decisions. First pilot v1 overstepped the terminal region. v2 rejected the step but its minimum step was too large. v3 halves steps approaching the 100 km cutoff or exceeding half a density bin in axis or radial eccentricity amplitude, and fails explicitly away from the cutoff. Halving the maximum step changed no primary exit or position validity flags. Diagnose the 62 synchronized and 7 original Cosmos false exits using ±10% changes to the initial rate only and separately to both rates, plus frozen shared initial rate with the dynamic equilibrium and tau. These are sensitivity tests only. Compare pre-exit short-horizon motion residuals and measured mean perigee where available. No threshold tuning.

### Geometry-dependent drag | development milestone closed

- [x] Implemented research.geometry_drag, geometry_study, geometry_summary, geometry_sensitivity, geometry_resolution and geometry_verify. The research-only prefix interface is research.geometry_verify.forecast(rows,lead_days,'results/drag-rates-v3'). Shared input checking and parameter loading with drag_rates.forecast. Preserved archived weights and prior results. No change to default position or survival outputs. All analysis uses uninterrupted issue clocks, no post-issue GP updates. Actual element times for rate labels, archived reference times for positions, nominal issue plus horizon for exit proxies.
- [x] Geometry feeds instantaneous orbit-averaged drag back into log axis and eccentricity, with continuous Kepler motion and scaled secular precession. Compare the geometry-only arm to the identical frozen-rate integrator (control), as well as to the prior analytical rate benchmark (dynamic). Same-day normalization cancels common density amplitude, retaining altitude profile shape. Projected weather adds the trailing seven-day denominator. Historical drivers are diagnostic only. RK4 steps split at UTC boundaries, with independent partial readouts. Terminal handling is a numerical proxy only.
- [x] Corrected annual development data replay. Primary evidence in results/geometry-v3 and geometry-stats-v1. 180-day medians beat SGP4 in 7/8 cells, vs only 3/8 improvements over dynamic and 4/8 nonworse p90s. At 30/90 d respective SGP4 median wins 5/8 and 4/8. Original Cosmos-1408 9,457 vs 9,462 km SGP4, paired within-panel 95% bootstrap for difference −751 to +869 km. Sync 10,837 vs 8,934, interval +723 to +3,060 km. Only original Fengyun shows a day-180 interval entirely favoring geometry vs SGP4. Repeated populations and weather prevent independent event-level inference. Reject general superiority and promotion.
- [x] Cosmos day 180 misses/false exits. Original dynamic 845/0, matched control 841/0, geometry 253/7, projected plus geometry 252/6, retrospective plus geometry 90/20. Sync dynamic 475/0, control 467/0, geometry 9/62, combined 9/58, retrospective 11/52. Geometry implies 246–258 too many remaining original objects and 50–57 too few synchronized even allowing unknown labels. A 100 km mean perigee threshold is not measured reentry. Do not suppress positions based on it. Sync 62 of 398 invalid position predictions, including 60 known false exits with nearby GP measurements and median 357 km perigee. On 336 common valid positions geometry still loses 9,570 to 9,472 km dynamic. 180-day median absolute phase error vs matched control changes from 5.93 to 5.24 turns on 566 common resolvable original arcs but 1.26 to 2.10 on 334 synchronized arcs.
- [x] results/geometry-sensitivity-v1. Scaling only the starting rate ±10% gives 58–65 synchronized false exits. Substituting shared initial gives 61. Scaling both rates ±10% yields 33–89 false exits and 17–5 misses respectively. Lowering both increases original misses to 307. Of the 62 synchronized false exits, 52 also exit with historical drivers. At day 30 the median predicted/positive observed motion-rate ratio is 1.206 for 38 available false-exit cases vs 1.098 among correct later cases. Sustained-rate uncertainty amplified by geometry matters. These perturbations are not calibrated probabilities and do not identify a physical density error.
- [x] results/geometry-replay-v1 verified 4,734 matched 180-day positions from prefixes and trailing drivers without target data as inputs. Max error discrepancy below 8e−8 km. Halving UTC steps changed zero exit or invalid decisions. 99th percentile position shift 6.95 m, maximum 1.014 km. results/geometry-refine-v1 on all 35 shifts above 100 m. Maximum difference between 32 and 64 steps/day 5.65 m and maximum half-day vs 64-step difference 779 m on that subset. This is numerical consistency, not absolute truth. All 434 tests passed including synthetic analytic and calendar checks.
- [x] Reproduction with .deps on PYTHONPATH, single-threaded CPU, new output directories. python -m research.geometry_study --out results/geometry-v3. Then python -m research.geometry_summary --study results/geometry-v3 --out results/geometry-stats-v1, python -m research.geometry_verify --study results/geometry-v3 --out results/geometry-replay-v1, python -m research.geometry_sensitivity --study results/geometry-v3 --out results/geometry-sensitivity-v1 and python -m research.geometry_resolution --study results/geometry-v3 --out results/geometry-refine-v1. No long job.
- [ ] Next decision is whether to build a separate probabilistic survival model preserving unconditional position forecasts. Evidence favors testing sustained-rate uncertainty against censored outcomes, with event-excluded calibration and a fixed-rate baseline, before any automatic use of predicted crossings. Keep the fixed 180-day objective. Do not tune a global damping multiplier or train another initial-rate network on these comparisons. Physical breakup inversion and operational collision probability still require independent observations. Sealed events and R6.1 unchanged.

### Sustained drag uncertainty and separate survival | locked development protocol

- Preserve every position readout, including invalid penalties, and retain the original uninterrupted clocks. No filtering, resetting, joint retraining, validation access, simulator, Git, manuscript or report changes. Development-only full cohorts, same catalogue labels as geometry-v3. Outcomes are catalogue decay status with ±1-day margin and later tracking evidence. Unknowns will remain unknown. No collision probability or physical reentry claim.
- Model a persistent multiplier on equilibrium C only, leaving initial rate, relaxation time, prefix and orbit integrator unchanged. Map to the event of reaching the 100 km mean-perigee proxy by 30/90/180 days. One shared draw over all times. Use log2 multiplier grid −3 to +3, spacing 1/8, tails assigned to endpoints. Check monotonicity, identical unit exits, coarser quadrature sensitivity and independent replay. Evaluate a lognormal location and spread fitted to catalogue outcomes, plus centered spread-only, bias-only and deterministic controls. These describe effective uncertainty including model/label discrepancy. No physical density identification.
- Exclude whole families (combined 2009, Fengyun and Cosmos-1408). For each outer family recalibrate only on original prefixes of the two remaining families. For those calibration rows refit drag on the other training family alone so no outer labels can feed back through the base rates. Use locked v3 rates for outer forecasts. Equal family and horizon weight, optimize known-label Brier score. Bound log2 location to ±1, spread 1/8 to 1.5. Score both panels separately. No tuning to outer results.
- Check Brier skill against deterministic geometry and fixed-rate controls, reliability bins and bias, known errors, ambiguous support, cohort count bounds and paired worst/best differences under missing statuses. Require improved known and worst-case paired Brier vs geometry on both Cosmos panels at 180 days, absolute known calibration bias ≤0.05 on both, no aggregate known Brier deterioration on other parents, check 30/90 d and sensitivity to transfer. Keep experimental if any gate fails. Do not use scores to suppress a position, silently count unknowns as survivors, or infer independently calibrated population intervals. Stop after failure attribution and numerical checks.

### Sustained drag uncertainty and survival | development milestone complete

- [x] Added research.survival_grid, survival_model, survival_check, survival_summary, survival_replay and survival_diagnosis. Research-only forecast(rows, source, details=True) in survival_model returns estimated survival at 30/90/180 days from prefixes, the centered comparison and explicit grid endpoint and zero-rate flags. No edits to position estimates, no survival filtering or reset. Treat probabilities as experimental catalogue-status scores. No simulator, Git, manuscript, report, title or validation updates.
- [x] Nested held-family separation. Refit corrected drag on one training family to generate original calibration predictions for the other, then reverse. Final forecasts use the two-family v3 base fit. Three-fold calibration excluding both 2009 parents together, equal training family and horizon weighting over known outcomes. Location, spread and point comparisons locked before outer scoring. All panels use one persistent equilibrium multiplier for the entire trajectory. Initial rate and 15 d relaxation stay fixed. Unknowns never receive training labels. Each endpoint's paired Brier bounds use the same unknown status for both methods. Within-panel intervals resample fragments only. They do not establish independent event replication.
- [x] Pilot survival-grid-v1 failed on two highly accelerated terminal integrations (34824 and 34980). Allowed further step halving away from the 100 km proxy in geometry_drag.advance with explicit failure at numerical limits. Guarded parallel outputs against incomplete workers. Preserved v1. Final results/survival-grid-v2 matched all 25,365 deterministic decisions at unit scale. Exhaustively verified 2,754,927 grid/horizon comparisons including calibration folds against threshold search (survival-check-v1). From target-free prefixes survival-replay-v2 reproduced both distributions and flags on 25,365 forecasts within 1.2e−16 probability for the primary. Grid coarsening leaves original/sync primary day-180 Cosmos Brier 0.0797/0.0687 vs 0.0800/0.0687. Decisions near 50% can nevertheless change.
- [x] results/survival-v1 and survival-stats-v1. On Cosmos at 180 days, known-label Brier (lower is better) geometry 0.1580 original / 0.0636 sync, fixed dynamic 0.5134/0.4252, fitted location and spread 0.0800/0.0687, spread-only with median multiplier one 0.1069/0.0490. Full fitted minus geometry paired all-status range −0.0790 to −0.0771 original, +0.0034 to +0.0054 sync. Fragment bootstrap 95% differences −0.0900 to −0.0658 and −0.0029 to +0.0139 respectively. Fitted exit bias −9.07 and +9.81 percentage points. Predicted survivors 798 and 329 outside possible ranges 638–650 and 435–442. At days 30/90 fitted scores 0.0138/0.0675 original vs geometry 0.0214/0.1280, and 0.0180/0.0509 sync vs 0.0109/0.0432. No uniform benefit.
- [x] Prespecified centered control improves known Brier in 19/24 cells and preserves those 19 gains for every assignment of unknown statuses. Cosmos paired bounds −0.0520 to −0.0505 original and −0.0170 to −0.0139 sync. Exit bias −14.52 and +4.53 percentage points, expected survivors 888 and 389. It fails the five-point bias gate. Other-parent pooled known Brier changes −0.00032 fitted and −0.00104 centered vs geometry. Centered probabilities at 50% recover the deterministic grid classification. No switch of the primary after scoring. Neither model is calibrated for deployment.
- [x] Failure attribution. Cosmos held-fold fitted multiplier median 1.243 with geometric standard deviation 1.582. Fitting only Fengyun vs only 2009 calibration rows moves expected synchronized exits 754 to 817. On 1,093 IDs with known day-180 outcomes on both panels, full fitted bias remains −13.46 and +10.02 percentage points, with different calendar endpoints. No attribution to population mix alone. 18,371 cases never cross on the finite grid, 1,003 always cross. Five known decay outcomes outside supported range. Diagnostic only, two cross by 16× and two more by 32×. 29745 has zero initial and equilibrium rate so no multiplicative uncertainty can produce an exit. Keep these as model failures, never physical certainties. See survival-diagnosis-v1. All 438 tests passed, including paired censor bounds, synthetic fit, extreme propagation and forecast order.
- [ ] Close this branch. Keep the centered model as an uncertainty benchmark only. The next substantial research decision concerns time-dependent common atmospheric forcing vs fragment-specific rate uncertainty. Require independent time-resolved forcing evidence and event-excluded tests before expanding the model. Do not tune per-event location or use the observed panel differences to rescale forecasts. Uninterrupted long-horizon objective remains primary. R6.1 frozen, remaining events sealed, Odyssey and Review 1 parked.

Reproduction in fresh output locations with PYTHONPATH=.deps, NUMBA_NUM_THREADS=6, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1. Run python -m research.survival_grid --out results/survival-grid-v2. Then python -m research.survival_check --source results/survival-grid-v2 --out results/survival-check-v1 and python -m research.survival_model --source results/survival-grid-v2 --out results/survival-v1. Use --source results/survival-v1 with python -m research.survival_summary --out results/survival-stats-v1, python -m research.survival_replay --out results/survival-replay-v2 and python -m research.survival_diagnosis --out results/survival-diagnosis-v1. No hour-scale job.

### Atmospheric forcing and fragment uncertainty | integrated development protocol

Keep original and sync clocks, 30/90/180-day uninterrupted position objective, frozen weights and 100 km proxy. No reserve, R6.1, simulator, Git, manuscript, reports, title or Review 1 changes. Address the common forcing question in one bounded development pass. No selection by outer outcomes.
1. Build an independent historical weather library from existing GFZ lagged drivers, 1960–2005 only. For each last available GP UTC day, choose seven non-overlapping 185-day weather sequences, closest in trailing 7/27/81 d F10.7, previous 81 d trend, 7/27 d Ap and season. Never match on future drivers. Use actual historical seasonal MSIS profiles and the same quadrature. These are scenarios, not forecasts known to be available in real time. Rebuild all point readouts with the ensemble mean density profile. Compare projected weather, frozen and original geometry controls on the same clocks.
2. Independent measurement and mechanism tests. Compare forecasts of exposure at CHAMP, GRACE-A, Swarm-A/B track heights using archived sampled density/MSIS residuals and daily orbit-average MSIS, clearly labeling derived quantities, support and shared errors. Test calendar-coherent GP changes with disjoint fragment halves, lagged placebo and independent density tracks. No future measurement in any predictor. Do not interpret fragment identity, Cd or A/m as independently identified.
3. For survival compare common weather alone, existing centered sustained-rate uncertainty, and both together. Use one shared historical path per issue date for all objects. Cross-fit a centered residual log2 spread using only nested original other-family inputs and outcomes. Report shared vs independent count dispersion for synchronized panels only. This is sensitivity to dependence assumptions, not coverage. Retain unknown outcomes and Brier bounds. Check monotone time, nominal-clock match, identical outcomes when pathways coincide, and independent prefix replay. No target-based choice of ensemble weights, member, damping or cutoff.
4. Require better 180-day known Brier vs centered on both Cosmos panels, robust to censoring, absolute calibration bias ≤5 percentage points and no other-parent pooled deterioration. No promotion of point model without improved 180-day median and nonworse p90 or failures vs dynamic across all eight cells and consistent superiority to SGP4. Retain failures. Diagnose generalization and stop after this mechanism, transfer and validation audit. Keep position and survival outputs separate.

### Independent evidence | calendar signal

- [x] research.common_evidence restricted annual GP to development member windows, rejected conflicting epochs, compared adjacent 7-day changes with the same three boundary measurements for each ID (nearest within one day). Removed the effect of changing axis/eccentricity approximately via a fixed family-median atmosphere evaluated at each arc's midpoint orbit. This normalization uses retrospective information strictly as a diagnostic. Retained negative slopes in signed changes. Disjoint SHA256-based ID halves, at least 12 objects per half. Spearman correlation of weekly half medians 0.952 combined 2009 (51 weeks), 0.999 Cosmos (41), 0.985 Fengyun (43). Adjacent changes share endpoints. No independent week or object significance claim.
- [x] research.common_tracks rebuilt sampled density series from local source archives without an MSIS correction and verified published-cache heights and counts. Cosmos contemporaneous vs four-week lagged correlation 0.824 vs 0.403 Swarm-A and 0.839 vs 0.435 Swarm-B (41 weeks). Fengyun CHAMP/GRACE-A 0.533/0.510 vs 0.377/0.392 (43 weeks). 2009 0.393/0.459 vs 0.372/0.441 (47/51 weeks). Support for simultaneous common variation is strongest on Cosmos. Shared catalogue errors, track altitude, time sampling and retrieval differences remain confounders. A contemporaneous correlation is not out-of-sample prediction. See results/common-evidence-v1 and results/common-tracks-v1.

### Common forcing and residual fragment uncertainty | results and decision

- [x] research.common_weather uses existing GFZ observed flux and eight ap values per day, with 162 prior days only for matching. For each last GP UTC date select seven 185-day windows from 1960–2005 separated by at least 185 days. Standardized squared distance on log 7/27/81-day mean F10.7, log ratio of successive 81-day means, log1p 7/27-day mean ap, plus squared seasonal distance divided by 30² within ±30 days. No target-based selection. The 1960–2005 archive is earlier than all four development populations. GFZ records are historical revisions. Operational availability is unverified. Prior cloud_atmosphere MSIS quadrature replicated. common-weather-v1 stopped on invalid profiles. v2 retained blocks, identified 2005-09-10 as nonfinite and excluded all candidate windows containing it, leaving 16,505 eligible starts. Verified selected dates and cross-checked sampled profile reconstruction at 1e−9. No interpolation over the failure.
- [x] common_grid, common_support, common_exposure. The library missed the prolonged quiet 2009 conditions. 27-day geomagnetic activity was below the seasonal library range on all 155 combined panel/date entries there. 42.2% of original 2009 dates were below seasonal 81-day flux support. Original 180-day mean forecast / retrospective MSIS at 450 km across unique dates 1.665 (2009), 1.380 (Fengyun), 1.022 (Cosmos). Member range spans the retrospective mean on 18.2%, 31.2%, 92.1% of those dates. This is a same-model diagnostic. The independent sampled residual transfer to an orbit-average proxy at observed height gives mean absolute log exposure errors on original Swarm-A/B 0.195/0.223 vs prior projection 0.353/0.378 over 97 supported dates. Sync 0.059/0.100 vs 0.007/0.053, one date. Original CHAMP/GRACE-A errors worsen in both older families. Windows overlap. No direct density measurements of debris or claim of independent altitude validation. Forecast interface now flags out-of-range drivers, retaining every case.
- [x] common_point. Arithmetic mean density of the seven scenarios with dynamic geometry, unchanged corrected rate weights and prior seven-day forcing denominator. Rejected as a position replacement. Day 180 improves median vs dynamic on 1/8 and vs SGP4 on 2/8. Cosmos 9,698 km original, 11,132 sync vs SGP4 9,462/8,934. On 558 paired original resolvable phases, median absolute turns improve 5.89 to 3.45 vs dynamic but synchronized 333 arcs worsen 1.26 to 3.37. Original misses/false 130/20 and synchronized 9/63. No use as a position filter. No parameter fitting on these results.
- [x] common_survival. Seven conditional trajectory distributions with shared historical forcing. Nested training family separation preserved. Marginalize scenarios before fitting residual log2 sustained-rate spread using original other-family calibration arcs only. Keep the residual multiplier centered at one. Retain weather alone, previous spread, original centered, fitted shift and hard geometry benchmarks. For Cosmos the residual spread falls from 0.865 to 0.746, without physically identifying A/m. Joint 180-day known Brier original 0.08234 vs centered 0.1069, paired unknown-label range for the difference −0.02524 to −0.0241. Sync 0.04930 vs 0.0490, difference +0.000105 to +0.0004. Within-panel fragment bootstrap intervals for the differences −0.02837 to −0.02108 and −0.00064 to +0.00116. Sync difference too small to establish worsening. Bias −9.65/+3.11 percentage points. Other-parent pooled Brier worsens by 0.000649. Fails deployment gates. Across 24 cells 10 lower known scores, 8 robust to all missing statuses. Shared-path model used for sensitivity only.
- [x] common_audit. On synchronized Cosmos, day 180, expected exits 719.4 vs catalogue-compatible 682–689. Each scenario applies to the entire date. Model-based count SD under conditional independence given scenario 107.95 vs fully independent marginal predictions 9.92. Same expected value in both. Total variance = 11,577.4 between-path + 76.5 conditional. Omitting one member in turn leaves SD 90.17–116.44. Dependence matters even though individual Brier changes little. Not a calibrated interval, actual error estimate, or directly measured fraction of physical variance. Do not apply common ranks to distinct issue dates.
- [x] research.common_predict.forecast read-only research API with separate position and survival and extrapolation flags. Reproduced all 4,734 matched day-180 positions to <8e−8 km and 25,365 survival estimates within 4e−16 from prefixes and archived weather, using no future GP or status features. Preserved prior outputs, all negative findings and the original unconditional long-horizon objective.
- [ ] Close weather analog selection. Do not tune to these events, apply a universal rate shift or introduce a larger network on this evidence. Retain shared scenario count sensitivity as the supported engineering contribution. The next major scientific requirement is external ensemble coverage across independent issue dates and events before claiming calibrated counts. Keep held events sealed pending distinct authorization and frozen protocol. No operational collision probability, debris A/m or physical breakup inversion claim. No change to simulator, Git, title, paper, reports or R6.1.

### Shared weather | verification and reproduction
- [x] Closed analog selection. Final suite 442 passed in 37.87 s. results/common-evidence-sha256.csv records 79 artifacts including the superseded v1 weather archive. Use weather v2 only. It excludes windows with a nonfinite MSIS profile on 2005-09-10. Independent coverage validation remains open.
- Reproduce in a clean output tree with existing development inputs and prerequisite archives, preserving every existing run. From project root in PowerShell

```powershell
$env:PYTHONPATH='.deps'
$env:NUMBA_NUM_THREADS=6
$env:OMP_NUM_THREADS=1
$env:MKL_NUM_THREADS=1
$env:OPENBLAS_NUM_THREADS=1
python -m research.common_weather --out results/common-weather-v2
python -m research.common_evidence --out results/common-evidence-v1
python -m research.common_tracks --out results/common-tracks-v1
python -m research.common_grid --library results/common-weather-v2 --out results/common-grid-v1
python -m research.common_exposure --source results/common-grid-v1 --out results/common-exposure-v1
python -m research.common_support --source results/common-grid-v1 --library results/common-weather-v2 --out results/common-support-v1
python -m research.common_point --source results/common-grid-v1 --out results/common-point-v1
python -m research.common_survival --source results/common-grid-v1 --out results/common-survival-v1
python -m research.common_audit --source results/common-survival-v1 --library results/common-weather-v2 --grid results/common-grid-v1 --out results/common-audit-v1
python -m research.common_predict --library results/common-weather-v2 --calibration results/common-survival-v1 --point results/common-point-v1 --out results/common-replay-v1
python -m pytest -q tests
```

### Atmospheric transfer check | fixed before scoring
- [ ] Freeze common-weather-v2. Jan/Jul UTC starts from July 2006 through January 2026. Exclude entire 180-day windows touching cloud-density-v1 dates. Evaluate 30/90/180 days, primary 180. Compare seven-member log mean density exposure empirical CRPS and mean-density point log absolute error to persistence of prior 27-day drivers. Check range coverage (75% rank reference under exchangeability only), misses, leave-year stability. Fixed 450 km retrospective MSIS isolates forcing. New GRACE-A 2011–12 and Swarm-B 2014–20 retrievals test transfer at observed coordinates and times, conditional on sampling. Require at least half planned dates, endpoints within 14 days. No tuning. Retain only as diagnostic unless both sources improve robustly and coverage supports transfer. Dates are separated, not statistically independent. No debris count validation, no reserve access.

### Fixed-altitude transfer | diagnostic result
- [x] results/transfer-fixed-v2. 28 non-overlapping 180-day reference windows outside cloud-density development dates. Equal day weight on density before log transform. Prior 27 complete daily driver vectors averaged then held constant, MSIS season changes normally. Analog 180-day CRPS 0.2036 vs persistence 0.1912, absolute log error 0.2845 vs 0.1912. At 30/90 days CRPS 0.1564/0.1855 vs 0.0928/0.1367. Fixed v1 halted for nonfinite MSIS. GFZ F10.7 values 573.4 and 938.6 preceded invalid 2006-12-07 and 2011-03-08. v2 retains raw records and omits these two reference days symmetrically. Omitting both entire windows still gives 0.1995 vs 0.1839 at 180 days.
- [x] Range coverage 21/28 hides six consecutive low misses across 2018–20 and one high miss July 2024. Exploratory subgroup CRPS 0.2918 vs 0.0950 on those six, 0.1795 vs 0.2174 elsewhere. Existing driver support flag catches five of six low misses. Replaying historical drivers on exact target calendar instead of analog calendar preserves all six low misses and gives overall 0.2059. The miss cluster was identified after scoring. Do not optimize a gate on these years. Only target windows are disjoint. Historical paths, preceding activity, cycles and past research archives can overlap.

### External atmospheric transfer | decision and stopping point
- [x] Retrieved both 2011–12 GRACE-A v2.3 ASCII archives (Zenodo 13287614 publisher MD5 verified) and 427/427 ESA Swarm-B DNSBPOD 0301 archives sampled every six days in 2014–20 (ZIP integrity checked). Isolated data/raw/transfer-v1 and results/transfer-data-sha256.csv. Nominal Swarm GPS-derived densities in kg/m³, altitude m converted to km. GRACE-A existing quality criteria every third day with GPS time adjustment. 80 evenly spaced valid samples per qualifying day, daily mean then equal days. Forecast drivers evaluated at actual track coordinates and target times. This conditional comparison uses future sampling geometry only for verification. It does not validate predicted positions. Observations are retrieved products with possible systematic errors.
- [x] results/transfer-track-v1. At 180 days Swarm-B 7/14 within ensemble range. All six 2018–20 retrieval windows below every scenario. Mean CRPS 0.4824 vs persistence 0.3806, point log MAE 0.6576 vs 0.3806. Leaving out each year in turn gives CRPS difference +0.0359 to +0.1602. In 2014–17 CRPS 0.2203 vs 0.3146. In 2018–20 CRPS 0.8319 vs 0.4686. Mean log bias +1.0495 decomposes into +0.5447 vs realized-driver MSIS and +0.5048 realized-driver MSIS vs retrieval. Persistence vs realized −0.0362. Persistence partly benefits from cancellation. Model mismatch and retrieval bias cannot be separated. GRACE-A only two eligible 180-day windows. CRPS 0.3911 vs 0.4609, point error 0.5495 vs 0.4609. Leave-year CRPS difference changes sign. No robust improvement.
- [x] Independently recomputed 402 CRPS rows from archived day means within 1e−11. 447 tests passed. Closed external atmospheric check. No replacement, recalibration, tuning, or operational claim. Do not equate atmospheric range coverage with count coverage. Separate event-level calibration still requires independent clouds. Keep sealed sets closed. Retain uninterrupted 180-day objective. Next engineering priority is testing how forecast errors affect conjunction screening on existing development arcs before using long-horizon conjunction results. No changes to R6.1, Git, simulator, paper, reports or title.
- Reproduction with prior common-weather-v2 and cloud-density-v1 in place, clean output folders and PYTHONPATH=.deps. Run python -m research.transfer_fetch then python -m research.transfer_check --mode fixed --out results/transfer-fixed-v2 and python -m research.transfer_check --mode track --out results/transfer-track-v1. Run python -m research.transfer_audit once per output directory with the directory as positional argument. decomposition.csv is the 180-day pivot of error by source, issue and model with realized error subtracted from each forecast error in two extra columns. Run python -m pytest -q tests.

### Propagation to conjunctions | development protocol
- [ ] All four development parents, same-epoch pairs grouped by three event clocks including cross-parent 2009. One hour centered on synchronized days 1/3/7/14/30/90/180. Compare original shared Neural ODE, regression and SGP4 with separate updates using only GP epochs through center minus one day. Hold historical weights fixed. Report latest SGP4 separately if a matched 7–14 day prefix is unavailable. Reference is near-center target TLE propagated over the same window, a catalogue proxy only. No physical impact labels or inferred collision probabilities. Retain invalid states and count misses. No validation access.
- [ ] Score exact pair retrieval within window at 5 and 25 km, timing and edge effects, nominal vs 2x review distance and union. Verify temporal refinement, quantify errors at proxy closest pass and check ambiguity with independent element epochs where feasible. Preserve long-horizon scoring. Accept improvements only with repeatable recall gains at explicit workload cost. Treat near-term refresh separately. Keep research code separate from Odyssey.

### First replay and bounded follow-up
- [x] 21 synchronized windows. Three unconfirmed catalogue targets excluded (one each at days 3/30/90). At 25 km fixed shared and SGP4 both recover 0/114 at day 180 vs 107/114 refreshed through center minus 24 h. Aggregated 24 h matched SGP4 1033/1266, shared 1013, union 1074 at 1467 reviews vs 1307 SGP4. 5 km 30/54, 32/54, 33/54. Use same-workload SGP4 comparison before crediting fusion. 60 to 15 s repeat for days 1 and 30 preserves all threshold lists. Investigate three slow passages with >1 s TCA change.
- [ ] Bounded follow-up. Evaluate 12 h GP cutoff with same histories, at least six hours before reference epoch. Compare matched models and latest SGP4. Score same-number nearest SGP4 pairs per window up to 50 km. No resizing to hit targets. Verify that rescoring flagged slow events using direct evaluations resolves interpolation effects. No further tuning.

### Propagation to conjunctions | completed development evidence and decisions
- [x] 13,667 object-window entries, 21 one-hour windows on the synchronized day-120 development cohorts, horizons 1/3/7/14/30/90/180. All available target matches within six hours, restricted to one event clock at a time. Three archived targets could not be confirmed in the conflict-cleaned replay. Removed 153 conflicting epochs in annual input. No held-event access. Matched targets use near-epoch GP mapped by SGP4 to a common TEME clock. This can favor SGP4 and shared catalogue errors. No physical truth, missing-object inference or operational false-alarm claims. Four invalid fixed SGP4 object windows, none on the 25 km proxy positives. Pairs counted once within window. Repeated objects and catalogues preclude independent-trial claims.
- [x] 25 km fixed SGP4 recovered 139/177, 138/249, 72/244, 38/172, 26/213, 3/97, 0/114 in horizon order. Shared Neural ODE 132, 130, 73, 37, 19, 2, 0 on identical denominators. Median relative error projected perpendicular to reference velocity at proxy TCA for fixed SGP4 3.09 km day 1, 89.19 day 7, 303.11 day 30, 3724.31 day 180. Shared 2.50, 106.39, 278.09, 3854.68 km. This is a position error diagnostic. Velocity, timing, curvature and edge effects also influence misses. Of 1266 proxy passes 67 at boundaries. No long-horizon pass prediction claim. Retain uninterrupted propagation as a separate objective.
- [x] Matched updates require a 7–14 d prefix, falling back to the original if unavailable. Refreshed SGP4 recovered 1033/1266 at 24 h vs 1128/1266 at 12 h with 1307 vs 1287 alerts, 274 vs 159 unmatched. Of hits 993 vs 1102 within 60 s. Cosmos 446 to 537/653, both2009 283 to 286/297, Fengyun 304 to 305/316. At 5 km 30 to 37/54. Shared 1013 to 1112 at 25 km and 32 to 38 at 5 km. Regression 997 to 1092 at 25 km. With latest GP irrespective of prefix, SGP4 1032 to 1127 at 25 km. Cutoffs are before window center. Assume epoch availability only for retrospective experiments. Even with the 12 h cutoff, 6035/13667 latest elements were over 24 h old at center. No promise of future receipt or reliable lead time.
- [x] Second disjoint epoch from (6,24] hours after center available for 11,316 object windows. 852 of 870 common-support 25 km positives reproduced, 36/42 at 5 km. Using the later reference alone, matched SGP4 703 to 782/871, intersection 699 to 774/852 (91 gains, 16 losses). At 5 km intersection 21 to 25/36. Later GP can share underlying observations. Diagnostic sensitivity only.
- [x] At 24 h doubling to 50 km to review 25 km passes gives 1192/1266 but 4775 SGP4 alerts. At 12 h the matched SGP4 + shared union retrieves 1154 vs 1151 for the same 1378 nearest SGP4 reviews per-window budget, 41 vs 42 at 5 km with 69 reviews. At 24 h 1074 vs 1071 and 33 vs 33. Dual list remains optional research sensitivity. No evidence for routine fusion. Prefer latest eligible short-term rescreening when receipt times permit and explicit age and invalidity reporting. research.pass_refresh.refreshed_screen uses receipt and epoch cutoffs by default, separate explicit epoch proxy, returns coverage, TEME states, stable pair IDs and UTC times. Reproduced every 12 h latest 25 km pair list. No automatic clearance on unavailable objects. No change to deployed code or model selection.
- [x] 15 vs 60 s full repeats on days 1 and 30. No pair changes at 5/10/25/50 km. Maximum distance difference 1.725 m, TCA difference 12.23 s. Three >1 s shifts on slow Cosmos learned passes (30–65 m/s). research.pass_review.direct_pass optional local position-only re-evaluation from either bracket agreed within 0.015 s and within 0.05 s of 0.1 s direct sweep. Use for time-sensitive slow passes with edge checks. No guarantee outside bracket. 349 interior passes at least 1 km/s with ±30 s support. Shift straight central crossings by actual 12 h latest relative position discrepancies at proxy TCA, holding velocity fixed. Median resulting miss 711.7 m, zero within 1 m, one within 10 m. Controlled scale sensitivity only. Neither contact accuracy nor calibrated collision probability can be inferred. End this branch. Future operational inference needs external precise paired trajectories, actual message receipt times, realistic object dimensions and validated joint covariance. Keep simulator, R6.1, reserves, Git, title, paper and reports unchanged.
- [x] 452 tests passed. SHA256 inventory results/pass-evidence-v1.csv covers 100 outputs. Reproduction requires existing development GP, frozen development weights, .deps and fresh output paths. Run in project root

```powershell
$env:PYTHONPATH='.deps'
python -m research.pass_inputs
python -m research.pass_replay --out results/pass-replay-v1
python -m research.pass_replay --out results/pass-fine-v1 --step 15 --horizons 1 30
python -m research.pass_score --root results/pass-replay-v1 --fine results/pass-fine-v1 --out results/pass-score-v1
python -m research.pass_inputs --half
python -m research.pass_short
python -m research.pass_audit
python -m research.pass_contact
python -m research.pass_stability
python -m pytest -q tests
```

### Precise trajectory validation | protocol before scoring
- [ ] 2023 Swarm A/B/C on the 5th, 15th and 25th monthly. ESA 0203 reduced-dynamic center of mass as reference, kinematic cross-check (shared GPS observations). Active spacecraft transfer only. Include existing Sentinel-1A precise dates as a separate consistency check. Restrict annual TLE scans to these four IDs. No sealed data. Compare shared Neural ODE and regression (equal average of existing development fold parameters), SGP4 on same 7–14 day histories, nearest GP ±6 h as reference sensitivity only. Never fit on precise labels. Compare center and relative error at 12 h, 24 h, 3/7/30/90/180 d cutoffs. Score simultaneous Swarm pair minima over common windows, 5/25 km when available. Retain all failures and missingness. Verify GPS/UTC, frame, product identity and cadence. No promotion based solely on maintained satellites. Stop at evidence on observation timing and catalogue error, no collision probability claims.

### Precise transfer | first checks and extension
- [x] 216 public ESA Swarm files, 108 dynamic and 108 kinematic. GPS noon ±1 h. 11 unique Sentinel dates. 797/833 eligible and finite, 664 matched GP comparisons. Smallest of 108 pair minima 33.255 km. No 5 or 25 km recall denominators. Large errors at Swarm A/C on May 5 and B on October 5 coincide with drops in mean motion. Keep all scores.
- [ ] Post hoc coverage extension without selecting close encounters. All 36 full Swarm product days, twelve disjoint 2 h windows each, same pre-window 12/24 h cutoff relative to center. No choice of window using predicted or observed distance. Check abrupt negative GP mean motion steps retrospectively for attribution only. Assess catalogue scoring reversals and paired forecast ranking. No tuning or deployment.

- [x] All-day extension 1,296 windows on fixed dates. None ≤25 km. Minimum 31.207 km. 2,395 eligible individual forecasts. No positive denominator.
- [ ] Separate diagnostic only. Retrospective nearest GP to 6 h block center (within 12 h) scan 2023 A/B/C. 3,983 pair blocks, 15 ≤25 km. Fetch dynamic and kinematic Swarm products for all dates with any GP minimum ≤30 km including controls. Score all three pairs on those dates using same 12/24 h and additional 3/7 day forecasts. Sampling conditioned on GP. Never estimate representative recall or tune from these.

### Precise trajectory validation | completed findings and decisions
- [x] Source checks. Swarm A/B/C NORAD 39452/39451/39453 and SP3 L47/L48/L49 per https://ilrs.gsfc.nasa.gov/missions/correspondence_table.html . GPS is the primary POD input per https://ilrs.gsfc.nasa.gov/missions/satellite_missions/current_missions/swma_general.html . ESA https://swarm-diss.eo.esa.int/ Level2daily/Latest_baselines/POD/RD and KIN version 0203. 264 verified ZIPs across 44 days in data/raw/precise-pair-v1. Dynamic and kinematic products share observations. Independent of TLE scoring, no independent breakup event. Existing Sentinel-1A POEORB is a separate transfer check on previously used dates. Data references in results/precise-evidence-v1.csv (303 file hashes). Only four active object IDs admitted from 2022 and 2023 archive streams. Rejected 259 conflicting duplicate epochs. No held events, R6.1, simulator, Git, paper, reports or title changes.
- [x] GPS to UTC offset 18 s checked against Astropy and SP3 headers. IGS20 Earth-fixed treated as ITRS, positions km, SP3 velocities dm/s, TEME round trip and velocity finite differences verified. GPS noon ±1 h 10 s reference grid, 60 s forecast grid. 108 fixed Swarm arcs, 11 Sentinel dates. 76,650 matched kinematic samples over 108 arcs, median of arc medians 7.42 mm, largest discrepancy 0.260 m. This measures product consistency only. 797/833 usable 7–14 d histories within one day of cutoff. 36 missing. All 797 forecasts finite for all three models. All replay arrays and ledger exactly reproduced. Equally averaged development-fold parameters for shared ODE and regression, same GP origins for SGP4. No re-fitting.
- [x] Swarm primary center position medians shared / SGP4 km by cutoff 12 h 0.549/0.570, 24 h 0.942/0.952, 3 d 3.617/3.557, 7 d 15.387/16.363, 30 d 447.172/525.390, 90 d 5512/5349, 180 d 9156/9732. At 30 d shared wins 67/105 (A/B/C 22/23/22) with leave-one-month win fraction 60.8–67.0% and mean error difference −75.3 to −29.5 km. Regression median 474.76 km. This is a development transfer signal only. 180 d mean shared worse (8606 vs 8428), wins 49/103. No consistent superiority, no long-horizon conjunction use. Separate Sentinel 30 d 51.67/122.60 and 180 d 476.22/824.40, small repeated active target with regression similar. Horizons and repeated mission dates dependent. No model change.
- [x] Reference sensitivity. 664 of 797 comparisons have nearest GP within ±6 h. In the 88 common Swarm 12 h cases median near-GP discrepancy 0.516 km vs precise orbit. Against catalogue vs precise reference, SGP4 median errors 0.262 vs 0.551 km, shared 0.274 vs 0.549 km. Individual winner changes 40/88, 15/82 at 24 h and 0/88 at 30 d. Keep both types of scoring distinct. Three 12 h SGP4 errors above 200 km (A/C May 5, B Oct 5) coincide with GP mean motion drops 0.012–0.016 rev/day. Possible orbit raising or element discontinuity, no command confirmation. Mean SGP4 error 13.915 km overall and 0.788 km without retrospective drop flags. Diagnostic only. Never condition forecasts on future steps.
- [x] 36 fixed days, 1296 two-hour pair windows (10 s reference samples through 7190 s, intervening 10 s gaps separately checked). No 25 km positives. Smallest 31.207 km. Separately screened 3983 six-hour retrospective GP pair blocks, fetched all eight days with any ≤30 km. This selection is biased. April 26 A/C GP closest 6.196 km but dynamic product 60.825 km at that time. Do not treat a near-epoch TLE as precise truth. Across all 288 selected windows 18 precise passes ≤25 km on seven dates, minimum 12.639 km. None ≤5 km. All 18 checked against kinematic relative vectors within five seconds of TCA, largest same-epoch product difference 0.158 m. Maximum reference 10 vs 60 s minimum-distance change across both panels below 0.30 m. Checked all 1452 inter-window gaps. None ≤25 km.
- [x] Selected 12 h forecasts all three methods found 15/15 supported passes, 3 missing, no extra alerts. At 24 h 13/13 with 5 missing and 2 extra. 72 h shared and regression 15/17 with 1 extra vs SGP4 15/17 with 7 extra. Seven days shared and regression 11/16 vs SGP4 9/16. Small selected sample cannot establish general recall. No contact, calibrated probability or debris validation claim.
- [x] research.precise_fallback.supplemental experimental review-only path for observation ages over 24 through 48 h at cutoff. Receipt times required unless explicitly simulating epoch availability. On selected 12 h windows 2/3 missing passes recovered but 2 extra alerts (May 17–18, precise misses 272/232 km). At 24 h recovered 3/5 with zero extra. No activation or change to nominal decisions. No stale automatic clearance. Retain unknown status for unscored pairs. Most useful next evidence is precise passive-object trajectories or independent ranging with matching histories, avoiding additional active-formation tuning. Preserve the original long-horizon objective and the current model.

### Precise trajectory validation | reproducibility
- [x] 457 tests passed on final rerun. All 303 archived hashes verified. Exact prediction arrays including NaNs, exact ledger, paired and supplement CSVs. Month sensitivity table differed by at most 1.71e−13 km after CSV round trip vs in-memory calculation, all 84 rows verified within 1e−12. No pending jobs. Commands below use fresh output paths with existing local annual archives, development models, Sentinel inputs and dependencies. No long training.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS=1
python -m research.precise_gp
python -m research.precise_predict --out results/precise-predict-v1
python -m research.precise_fetch
python -m research.precise_reference --out results/precise-ref-v1
python -m research.precise_score --out results/precise-score-v1
python -m research.precise_full
python -m research.precise_search
python -m research.precise_extra
python -m research.precise_full --selected
python -m research.precise_check
python -m research.precise_audit
python -m research.precise_predict --out results/precise-replay-v1
python -m pytest -q tests
```

### Passive orbit validation | protocol before scoring
- [ ] 2023 public ILRS/EDC monthly CRD normal points on Larets, Starlette and Stella passive spheres. Separate inactive Envisat transfer. Match only these IDs from local 2022/23 histories. One middle normal point per qualifying station pass, paired two-way range at common reflection time. Check frame, time, location and raw observation corrections. No reconstruction of full position from scalar ranges.
- [ ] Reuse frozen equal-fold shared ODE, regression and SGP4, same 7–14 day prefixes ending within one day of 12/24 h and 3/7/30/90/180 d cutoffs. Score absolute range errors by object and day with equal object weighting, failures, availability, station sensitivity and near-epoch reference reversals. Inspect adverse cases. No fitting on observations, no changing the sealed protocol. Stop without promotion if performance varies across satellites or horizons.

- [ ] Added complementary EDC NSGF rapid SP3 check after locating four-day SLR orbit fits. Select the 5th/15th/25th product each month per sphere, exact middle grid knot, Earth-fixed UTC, no extrapolation. Cross-check against direct range sessions with high-order interpolation. These are orbit estimates sharing laser observations, not a second independent truth source. Compare these against identical forecast policies separately from the range scores.

### Passive validation | data audit
- [x] Pilot v1 had thinning CRD1 coverage after June. Combined both CRD generations in v2, station/target/time deduplication and pass grouping. 170857 raw normal points including six Envisat passes. 25054 duplicate rows and 14 conflicting records. Matched 52 weekly 2023 ILRSA SINEX solutions with maximum station age 14 d. 107 of 108 NSGF products available. Stella 230715 only had DGFI, kept missing. Station 1891 Starlette 2023-11-23 range differed from coincident orbit by 3651.6 m. H4 station system delay flag was zero. Preserve v2 and rerun v3 rejecting all 200 normal points without the applied delay flag, without filtering on residuals. Verify matched projections, sensor disagreement and model ranking. Sources https://ilrs.gsfc.nasa.gov/docs/2021/crd_v2.01e2.pdf and https://ilrs.gsfc.nasa.gov/missions/correspondence_table.html .

### Passive transfer | completed validation
- [x] Primary data ftp://edc.dgfi.tum.de/pub/slr/ from International Laser Ranging Service via EDC. data/npt_crd and data/npt_crd_v2 monthly files (Larets 27944, Starlette 07646, Stella 22824). Inactive Envisat 27386 six usable passes over five dates, separate and insufficient. 52 ILRSA weekly v90 position solutions and 107 NSGF rapid SP3 products from products/pos+eop/weekly and products/orbits/rapid. No protected validation data. 2022/23 annual TLE scan admitted those four IDs only, removing conflicting duplicate epochs.
- [x] Primary corrected run v3. 170657 normal points with ground transmit epochs and applied station delay, 25054 exact duplicates, 10 conflicting rows excluded. One central observation per station/target pass split at >900 s. 17582/18024 passes within 14 days of a weekly station solution, using 34 sites. Forecast laser positions at tx + half measured flight time, rotating station at both endpoints, mean path length compared to c times flight time divided by two. Approximate UTC, station dynamics and no refraction or target optical-center correction. 105863/123074 matched lead-pass cases, all three methods finite. Range errors are one-dimensional. Larets, Starlette, Stella medians over UTC days of within-day medians, averaged equally over objects. No repeated-pass significance claims.
- [x] Independently of GP, check NSGF Earth-fixed UTC rapid SLR fits at the middle native grid epoch, transform to TEME. These are estimated trajectories sharing tracking data, not independent of the normal points. 680/749 matched center forecasts. Check 6196 overlapping laser passes via 12-point local interpolation vs 10-point (max difference 0.010 m). Median absolute range discrepancy 3.42 m, p99 11.67 m, maximum 72.87 m. Preserved the 3651.56 m discrepancy in the unfiltered pilot. No exclusion by error.
- [x] At 30/90/180 d laser balanced absolute range errors km shared 1.827/19.736/100.028 vs SGP4 2.181/20.921/102.199 and regression 1.865/19.654/99.903. Primary orbit center 3D balanced errors shared 6.566/56.472/323.278 vs SGP4 6.899/72.779/315.559 and regression 6.351/58.082/320.622. Both measures favor shared over SGP4 at 30/90 d under every leave-one-month check. Day 180 conclusions vary with calendar and target, particularly Larets 805.77 vs 756.81 km at orbit centers. Fixed sample 90 d Envisat range shared 28.74 vs SGP4 6.75 km, no broad inference. No consistent advantage over regression. Preserve shared and all controls without retraining or promotion.
- [x] Same-epoch comparison at passes with SP3 coverage. At day 30 switching between observed range and 3D error changed the winner in 1019/5131 cases, with only 6 flips between observed and SP3-projected range. At day 180, 721/5879 winners changed with 3D and zero between the two ranges. The ranking effect mainly reflects projection. At day 180 pass-sampled 3D balanced shared 318.78 vs SGP4 335.92 km, opposite the prespecified center sample. Retain both, do not select a metric or sample for favorable outcomes. No collision calibration or debris validation claim.
- [x] 463 tests passed. 289 input and output hashes checked in results/passive-evidence-v1.csv. Reproduction in clean output folders, existing annual archives and frozen development weights required. Main run commands below. Optional pilot before corrected run via python -m research.passive_combined --pilot. Original partial pilot uses research.passive_observations, passive_reference, passive_predict --out results/passive-predict-v1 and passive_score. No Git, paper, title, report, simulator, R6.1 or reserve changes.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS=1
python -m research.passive_gp
python -m research.passive_fetch
python -m research.passive_fetch --v2
python -m research.passive_products
python -m research.passive_combined
python -m research.passive_paired
python -m pytest -q tests
```

### Recommendation after passive validation | proposed only

**Forecast cloud exposure along a satellite orbit.** Keep individual 30/90/180 d tests and short-term refreshed conjunction lists. Add an independent long-horizon output for the expected count of tracked fragments inside a specified moving volume, averaged over a target orbit. This ties breakup, phase dispersion, drag and survival to the asset question even after individual phases drift. A count in a neighborhood is not a probability of impact.

Prior art includes [NASA SBRAM](https://www.orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/odqnv24i3.pdf#page=9) and [Giudici et al., Acta Astronautica 2024](https://doi.org/10.1016/j.actaastro.2024.03.067). Density-based assessment itself is established. Potential contribution is to measure when encounter-specific forecasts lose skill but aggregate exposure remains predictable. Keep shared atmospheric forcing, uncertain survival and phase dispersion separate. Test phase coherence before assuming uniform orbital phase.

One bounded development comparison, no new training initially. Prespecify target paths, physical neighborhood sizes, clocks and scoring rules before looking at outcomes. Compare fixed SGP4, shared ODE, regression and a phase-randomized baseline on the same tracked objects. Start with known synthetic truth and then matched historical GP proxies, report unobserved members separately. Check absolute count errors and rankings at 30/90/180 days across held development families. Stop if sparse support or sensitivity to sampling scale prevents comparison, or if there is no improvement beyond simple phase mixing. No deployment or calibration claim. No changes implemented for this proposal.

### Cloud exposure | locked development protocol before scoring
- [ ] Preserve 30/90/180 d uninterrupted propagation, no training. Work only on four development parents on three synchronized family clocks (2009 joint). Controlled circular TEME probes at 400/550/800/1000 km, inclinations 53/82/98 degrees, nodes 0/45/90/135 degrees and four quadrature phases at center. Evaluate mean number inside 150 km over one probe period centered at each horizon, 50/300 km sensitivity. These are synthetic moving neighborhoods, neither impact cross sections nor operational targets.
- [ ] Verify analytic circular cases, controlled coherent and dispersed clouds and numerical convergence first. Compare fixed shared ODE, regression and SGP4 against near-epoch catalogue proxy on confirmed same-ID common valid arcs. Use later GP on identical eligible subsets for reference sensitivity. Count dropouts, unobserved, and censored separately. Also compute full-prefix research outputs with survival-weighted sensitivity separate from conditional scoring. No implicit zero for an untracked object.
- [ ] Phase controls for each model. Randomize fragment mean anomaly on the frozen osculating ellipse at center and analytically average over one circular target orbit. Second control integrates over uniform initial target phase on the actual forecast arcs. Check measured phase alignment at center. No use of reference phase in forecasts. Score equal-probe MAE of mean count, Spearman ranking and positive support. Compare relative to zero and mixed SGP4, report by family/horizon with equal cell weight. Stop on sparse support (fewer than half probes positive in primary cell), unstable resolution or no consistent improvement beyond mixing. No tuning, no claim of calibrated counts, probabilities or untracked debris. Only recommend a replacement if improvements repeat across families and 150/300 km without a ranking loss. R6.1 frozen, reserves sealed.

### Exposure | first findings and verification plan
- [x] Controlled 256-object compact and dispersed clouds passed the analytic circular and opposite-direction checks. At 150 km fixed forecast MAE 0.000039 vs phase average 5.555 for a coherent cloud with known phases. For independent phase draws, 0.728 vs 0.494. Development replay supports retaining both outputs. Fixed phase useful at 30 d in two families. At 90/180 d mixed SGP4 improves all six 150 km cells vs direct SGP4. Comparable aggregate results for the three mixed propagators. No basis for further training or a universal switch.
- [ ] Close with a center-state calculation and verify every archived mixed output. Keep invalid state coverage, geometric residence and atmospheric survival scenarios explicit. Check phase sampling, within-altitude skill and smaller support. No fitted corrections or changes to primary comparisons.

### Long-horizon cloud exposure | completed development milestone

- [x] Implemented research.cloud_exposure for direct swept residence, uniform target phase and uniform fragment mean anomaly. Added research.exposure_forecast for rapid center-state forecasts. The output is the average count of tracked objects within a moving spherical neighborhood over one circular target orbit, also expressed as fragment-seconds. Uniform mean anomaly uses eccentric anomaly quadrature with dM/dE weights on the fixed osculating ellipse, then the exact circular arc fraction for each point. Conditional on the supplied geometry, no impact cross section or independence of fragment phases required for the mean. Real phase distributions may remain nonuniform.
- [x] Four development populations on three synchronized clocks. Combined 2009 scored once per horizon, with separate parent diagnostics. 192 controlled circular probes, 50/150/300 km. 9936 issued object-horizon entries, 4943 confirmed GP matches, 4939 common valid arcs, 4029 also having a later reference. Partial visibility and survival selection are material. 2207 unknown statuses on the issued panel. Results concern tracked subsets. No zero substitution for missing objects. The 50 km test is sparse (33–71 positive probes per cell). At 150 km every cell had 103–162 positive probes. No 50 km recommendation.
- [x] Across six equally weighted 90/180-day cells at 150 km, phase averaging decreased count MAE in all six for each propagator. SGP4 0.007521 to 0.006231 (17.2%), shared ODE 0.007957 to 0.006080 (23.6%), regression 0.007989 to 0.006074. Shared mean Spearman 0.756 to 0.819. At fixed altitude the corresponding correlation of within-band ranks was 0.334 to 0.446. Frozen issue geometry with uniform phase 0.018214 MAE, 0.681 rank, 0.061 within altitude. Orbit propagation adds value. The apparent advantage of shared over mixed SGP4 was small and inconsistent (3/6 cells). Regression essentially tied. No superiority claim or retraining.
- [x] At 30 days shared MAE 0.009041 fixed vs 0.009520 mixed, SGP4 0.008391 vs 0.009522. Mixing helped Cosmos but hurt both older families. Median absolute SGP4 phase offsets in degrees at 30 d were 25.44 Cosmos, 0.46 combined 2009 and 0.48 Fengyun. Day 180 offsets 80.63, 14.75 and 19.15. Uniform phase is a model of uncertainty, not proof the entire cloud is randomized. At 300 km 90/180 d mixed SGP4 wins 4/6, mean MAE 0.02940 to 0.02662, shared 0.03637 to 0.02650. Retain fixed and mixed outputs side by side with horizon and scale. No automatic switch.
- [x] Second-reference GP sensitivity on matched support at 150 km 90/180 d shared 0.007402 to 0.005703, SGP4 0.006796 to 0.005848. Earlier and later records can share tracking errors. Full 15 s grid checked against 5 s and 512 vs 1024 ellipse samples on the same 48 probes per cell. Identical valid ID sets and maximum change in cell MAE below 0.000026 fragments across scales. Probe subset changes can reverse individual comparisons. No independent significance claim. Analytic and controlled tests include coplanar, opposite direction, eccentric, missed-between-knots and coherence controls.
- [x] Full-prefix sensitivity uses only model-valid arcs and reports missing mass. Example Cosmos day 180 shared 918 valid of 1124. At 150 km geometric mean over probes 0.046871, survival-weighted 0.026589 (149.42 fragment-seconds per orbit averaged over probes). Seven shared historical forcing paths give probe means 0.018401–0.037846, holding position geometry fixed. Model-dependent sensitivity, no calibrated interval or coupled weather-trajectory ensemble. Never score survival weights on known survivors as if they represented the full cloud.
- [x] All 27 model/family/horizon center-state replays agree with stored geometric and scenario aggregates within 2.7e−15. 470 tests passed. 98 result hashes verified in results/exposure-evidence-v1.csv. Main tables results/exposure-score-v1/{coverage,scores,forecasts,matched,alignment,probes}.csv and results/exposure-verify-v1/{checks,resolution,summary}.csv. Close this branch under the prespecified stopping rule. The scientific contribution is the comparison of forecast usefulness across phase and resolution regimes. No change to original long-horizon position tests, R6.1, reserves, Odyssey, Git, paper, reports or title.
- Reproduction from root with prior development archives, pass-input-v1, pass-replay-v1 and common-survival-v1. Use fresh output paths. No long jobs. For standalone use run the last forecast command with a new output path. Input NPZ requires unique string ids and one simultaneous TEME states array (N,6) in km and km/s. Optional boolean valid mask, survival (N,) or (N,M) aligned scenario probabilities, targets (altitude km, inclination, node, phase in degrees) and increasing radii in km. The phase-averaged output is invariant to target initial phase.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS=1
python -m research.exposure_synthetic
python -m research.exposure_replay --out results/exposure-replay-v1
python -m research.exposure_replay --fine --out results/exposure-fine-v1
python -m research.exposure_score --out results/exposure-score-v1
python -m research.exposure_audit
python -m research.exposure_verify
python -m research.exposure_forecast results/exposure-verify-v1/example.npz results/exposure-verify-v1/forecast.npz
python -m pytest -q tests
```

### Observation-aware forecasts and real breakup calibration | development protocol
- [ ] Freeze the existing day-120 issue cohort, three independent event groups (2009 together), 30/90/180 d, 192 probes and primary 150 km radius with 50/300 km checks. Predict catalogue-visible occupancy from prefix-only availability fitted outside each group. Compare unweighted and constant-rate controls. Audit tight ±6 h vs ±1/3 d references, inverse weighting and model-assisted recovery against the expanded observable subset. Separate unsupported trajectories, survival/weather sensitivity and phase mixing from observation probability. Never impute absent objects as physical zeros.
- [ ] Compare early and delayed catalogue orbital distributions with isotropic NASA-style spacecraft collision impulses on pre-event parents. Test one velocity multiplier from other events only, repeat seeds, check orbital size, eccentricity, inclination, Gabbard structure, plane growth and differential drag. Keep detection and delay limitations explicit. No yield, physical A/m or energy inference from selected fragments.
- Adopt only for consistent transfer across events against simple controls without material secondary regressions. Otherwise retain diagnostics and close the branch. Run numerical and regression checks. Only four development clouds, sealed populations excluded, R6.1 frozen.

### Observation phase completed | follow-up cadence controls
- [x] observed_inputs and observed_cloud v2. Same 4,943 tight states verified against legacy references before prediction matching. Of 9,936 issued rows, 8,178/8,434 have valid ±1/3 d arcs. 339 shared trajectories unsupported. No unsupported case silently treated as a successful zero. Status labels are separate from window availability.
- 150 km equal-cell visible-count MAE 0.009712 logistic vs 0.008792 outside-event constant. Follow-up within-prefix pooled cadence × joint survival 0.008556, loses at 50 km and on average for Cosmos and 2009 at 150. No promotion. Retrospective ratio 0.008256 vs naive 0.012530 and IPW 0.013763 on ±3 d. Ratio requires known expanded size. Synthetic selective loss favors model-only over IPW. Phase blend 0.009093 vs mixed 0.009170 at ±3 d, worse in all six 90/180 d cells. Blend is exploratory because underlying cross-fit training overlaps. Conditional independent and common-weather SDs exclude geometry and observation error.
- [ ] Breakup implementation lock. Fit log IQR ratio of mean semimajor axis on first epochs within 30 d of event, average parents within event then other events equally. Evaluate full impulse map against unscaled baseline, 3 seeds, later first epochs and snapshot drift, test sensitivity to event epoch and minimum size. Compare Gabbard distribution and orbital plane dispersion. No individualized event fit for deployment.

### Follow-up checks before final interpretation
- Breakup v1 invalid, perigee alone admitted hyperbolic trajectories. Preserved and replaced by bound-only v2 with runtime warnings fatal. Initial transfer gains in Gabbard shape accompanied by poorer Cosmos inclination and ASAT node widths. Check whether a fitted minimum-size selection alone explains gains, refine 2009 pre-event closest approach inside ±60 s, and test 14-day/60-day first-epoch definitions. Keep fixed model choices.
- Audit missing membership outside the 3,312 issued IDs against all four archived development clouds. Compare same SGP4 mixed forecasts using all recent singles vs issued-only, no future member injection. Report late, stale and unsupported members separately against ±3 d catalogue, with 150 km primary. This tests catalogue completeness, not untracked debris.

### Completed | Development whole-cloud membership, observation and breakup
- [x] Four indexed development parents only, three independent event groups. No R6.1 changes, validation reads, Git, simulator or manuscript edits. 477 tests passed, 7 new tests rechecked. No long jobs.
- [x] Observation audit. Of 11,394 supported ±3 d GP object-horizons, 8,434 were issued, 1,156 additional had recent GP, 1,722 first appeared later and 82 were stale. Late entrants contributed 15.8% of summed 150 km reference occupancy. Epoch availability is not publication time. No claim for unseen or untracked debris. Of 2,207 previously uncertain issued labels, 2,146 have ≥2 distinct vetted GP epochs in (1,30] days after target, leaving 61. No conflicting exits under that rule. Scoring only, no refit. Equal-cell revised exit Brier centered 0.01270 vs joint 0.01554. Not physical reentry validation.
- [x] Added disjoint recent-only SGP4 fallback to mixed issued forecasts. On ±3 d whole-catalogue references, 150 km equal-cell MAE shared + centered survival 0.015500 → 0.013038 (15.9% improvement), regression 0.013036, plain SGP4 extended 0.012231. Joint survival shared improves across all three groups at all radii averaged over horizons. Plain matched support shared 0.015120 → 0.013294 vs SGP4 0.014510 → 0.012231, deficit concentrated in Cosmos. Broad-window improvement also at ±1 d, reverses for tight visibility at ±6 h. Keep explicit membership option for broad catalogue exposure only, never conflate unmatched geometry or stale orbits with death. No universal superiority, no Pc.
- [x] Breakup v3 supersedes v2 with refined 2009 pre-event GP approach (−0.204 s from 16:56 UTC, 0.698 km nominal miss, not measured impact). First 30 d 1,829 fragments. Three seeds × 24,000 draws each, equal event weighting, pre-event mean orbit, exact two-body impulse, bound and perigee >100 km, secular J2 node only. NASA-style conditional spacecraft prior, no event yield/mass/energy claim. Equal-event projected perigee/apogee quantile distance 101.62 → 54.35 km (−46.5%), fitted size-only 68.02. All 24 parent/run contrasts positive including ±60 s and 20 cm sensitivity. 60 d 108.13 → 51.80. 14 d 216.38 → 412.93, Cosmos n=3 and Fengyun n=34 unusually wide. Do not infer immediate release from this selection. Width scaling worsens Cosmos inclination and ASAT node spreads. Iridium width still ~111 vs 42 km. Day 30–300 matched B* vs semimajor loss rank 0.57–0.83, Cosmos only 171/487 matched. Snapshots are drift diagnostics without synthetic drag, no physical A/m recovery. Retain scale for conditional research comparisons only.
- Timing references https://celestrak.org/events/asat.php and https://ntrs.nasa.gov/citations/20090017680 and https://www.eusst.eu/newsroom/news/eu-sst-confirms-fragmentation-space-object-cosmos-1408 . Size and A/m branch as research/cloud_area.py, velocity as research/resolved_breakup.py.
- Reproduction from existing exposure-replay-v1, common-survival-v1 and development archives in a fresh results namespace only. Set PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.<module> in order observed_inputs, observed_inputs --parents, observed_cloud, observed_members, observed_hybrid, observed_followup, observed_breakup, observed_controls, observed_verify. Retain previous versions. Current results observed-inputs-v1, observed-cloud-v2, observed-members-v1 (hybrid-v2), observed-breakup-v3. Run python -m pytest -q tests.
- Stop tuning these scalar corrections. Next priority is a fixed development test of delayed catalogue entry with total occupancy and uncertainty, compared to no arrivals and simple extrapolation. Separate entry from physical generation. Require gains over both controls across event groups before adopting. Keep validation sealed.

### Delayed-entry follow-up | executed in this milestone
- Initial pandas column collision fixed before scoring. Forecast number of future visible late IDs from recent first appearances (days 90–120) times mean ratio of other two event groups at each horizon. Use recent supported SGP4 mixed shapes per entry. Linear rate and zero controls, oracle size diagnostic only. Preliminary ±3 d transfer helps shared at 150 km in 6/9 cells but harms plain SGP4 on Cosmos. Check ±1 d, 15/45 d history, regression and survival controls, and score direct arrival exposure separately for cancellation. No additional tuning. Two-source range is sensitivity only.

### Delayed catalogue entry closed | supersedes the proposed next test above
- [x] research.observed_arrivals and research.arrival_audit after observed_hybrid. Fixed pandas mode column access before first successful scoring. Independent recomputation matches all 216 original comparisons for MAE, RMSE, bias and direct arrival MAE. 5,832 audit rows cover 3 groups × 3 horizons × 2 observation windows × 3 history lengths × 3 models × 3 survival choices × 4 controls × 3 radii. Outputs in results/observed-members-v1. One observation cohort per event, not independent replicates.
- At 150 km and 30 d history, missing-component MAE improves 0.007112 → 0.004996 (±3 d) and 0.004786 → 0.003482 (±1 d). Shared centered total MAE 0.013038 → 0.011936 for ±3 d but 0.011440 → 0.011569 for ±1 d. Even oracle counts 0.011602 at ±1 d. Number of supported late rows 1,722 vs 1,095. Existing-object overprediction in 8/9 tighter cells offsets omission. At ±3 d, day 180 Cosmos predicted 203 vs 74, 2009 predicted 145 vs 411. Aggregate improvement can hide incorrect membership. Regression centered 0.011938 effectively ties shared, plain SGP4 worsens 0.012231 → 0.012518. No default correction, selected window or Neural ODE superiority claim.
- Close both requested milestones. Retain observation-aware accounting, recent-only benchmark extension, delayed-entry scenarios and calibrated conditional release as separate development tools. No physical cloud census or universal release calibration. Further progress requires independent detection/size evidence or a new validation decision, not further tuning of these three events. No unsealing authorized.

- Final verification after all follow-ups: 478 tests passed in 44.01 s, including the target-event exclusion test for late entries. This supersedes the intermediate 477 count.

### Independent size and detection | development protocol
- [ ] Restrict joins to the four clean development ID sets. Check catalogue RCS class as retrospective stratification only, reject zero numeric placeholders. Compare first epoch, early/late composition, snapshot support and orbital width within class. Reweight early classes to later composition, compare unweighted control on held later first epochs, report overlap. No RCS-to-diameter or release-time inference.
- [ ] Check independent radar campaigns, size support vs simulated 0.11–2 m and timing vs first GP. Test broad altitude consistency with published inclination and peak bands, explicitly separate residence from flux. Require matched sensor response, epochs and object labels for any physical calibration. Preserve all prior versions. No sealed access or production promotion from aggregate evidence.

### Radar evidence | intermediate findings and last diagnostic
- 5,896 development joins, all numeric RCSVALUE placeholders zero. Cosmos has only one SMALL of 448 early SMALL/MEDIUM cases. Oracle later mix increases projected full W1 from 32.31 to 40.58 km equal-event. Original velocity correction retained within both classes. TIRA three spotlight campaigns show early detections outside GP coverage. No physical length conversion. HUSIR altitude hit matches parent-only, so no discrimination.
- [ ] Check RCS as a retrospective incremental predictor of matched day 120–150/210/300 mean semimajor loss and reference availability outside each event group. Compare geometry, geometry + B*, then class. Require consistent event transfer at both long horizons. No operational use without dated issue metadata. Test and close.

### Completed | independent radar and catalogue selection evidence
- [x] Four historical development parents only. No sealed evaluation, R6.1 change, Git, simulator or paper edits. 484 tests passed including six new tests. No long training required. Results radar-selection-v1 plus radar-source-v1. No production changes to velocity, drag, yield, collision radius or completeness. Conditional tracked-cloud claim only.
- [x] Verified 5,896 IDs against launch and debris type. 5,651 had first epochs in replay, 245 absent. Six LARGE and six unknown kept in inventory, excluded from SMALL vs MEDIUM. Median first epoch days SMALL vs MEDIUM among observed IDs Fengyun 124.9 vs 32.5, Cosmos 1408 86.3 vs 38.6, Iridium 175.0 vs 26.8, Cosmos 2251 152.2 vs 26.4. Retrospective class and first GP epoch cannot establish diameter, sensor discovery or public release timestamps. https://www.space-track.org/documentation/loadLegendRCS
- [x] Even knowing later class proportions, 30 d reweighting worsened full projected W1 in three parents. Only 133/200 Cosmos resamples retained both classes, ESS about 10 of 448, single SMALL carries 31%. No correction. Independently reproduced 24 prior early shape scores. Using existing other-event velocity multiplier on later first epochs reduces trimmed projected quantile distance in all 72 correlated contrasts across seeds, cutoffs and classes. At 30 d cutoff, equal-event MEDIUM 114.30 → 61.72 km, SMALL 124.20 → 71.21 km. Medium-only fitting 61.87/71.40. No replacement. Score definitions differ from full W1.
- [x] Independent observations. TIRA Tables 1–2 and Fig 7 from https://conference.sdo.esoc.esa.int/proceedings/neosst2/paper/38/NEOSST2-paper38.pdf SHA256 92616916D8A5F97ABEC56F70914BF981499224A7E81A25DB7B2F8B0470751722. Identical extracted bar counts at two resolutions. 290 zoomed events vs 299 total, approximately 183 below 11 cm equivalent diameter (180–183 allowing one bin, outside-zoom events not classified). 86/52/161 detections vs 0/1/1 first GP epochs by each start. Spotlight geometry and range sensitivity vary. No conversion to NASA characteristic length, physical number or detection probability. Selection is real, radar-only population unresolved.
- EISCAT Kastinen et al. Table 1 https://www.diva-portal.org/smash/get/diva2%3A1707346/FULLTEXT02.pdf read via web, direct download unavailable. Extracted counts have residuals 60 and 100 for UHF Nov 29 and ESR32 Nov 23, confirmed alternate host text, both excluded. Five internally consistent rows 56 linked and 624 possible events, selection-dependent and possibly repeated. Published code inventory points to DVC, no matched truth table identified. NASA https://ntrs.nasa.gov/citations/20250002369 Figs 7–10 cached manis.pdf SHA256 9DA8D85FED10C48CFE44385BAA206EFB97FCDA016F1DF70D4B07CE2D5BEC5D7E. Three of four broad radar peak bands contain modal 50 km residence bin even for parent alone. Iridium 750–800 vs 700–750 km. Neither sensor flux nor discriminating validation.
- [x] Geometry + B* versus same plus class, outside-event boosted trees. 9,540 matched loss estimates unchanged. Forced separate fitting worse all six long cells. Availability Brier improves 7/9 but fails Fengyun at 30/180. Day 120 ±3 d to subsequent snapshots retrospective only. Rejected operational RCS, no class-adjusted drag branch. No raw observation linkage demonstrated. Need dated per-fragment sensor observations and response before any physical size calibration.
- Reproduction with existing observed-breakup-v3 and cached tira.pdf, fresh output path only. Set PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run python -m research.radar_selection then radar_campaigns (pdftoppm), radar_breakup, radar_decay and radar_verify with same module prefix. Run python -m pytest -q tests. Scripts preserve prior outputs. Stop these scalar/class experiments. Keep conditional calibration and catalogue completeness diagnostics separate from physical cloud claims.

### Radar branch closed by user | objective reassessment
- [x] Close size and detection work. Preserve radar evidence and negative results. Reopen only with new dated sensor response or matched independent observations. This closes a research line, no Git action. R6.1 frozen, all reserves sealed. No experiment, manuscript, report, title or simulator change in this reassessment.
- Original project-handoff sections 2–3 remain the comparison point. Core implementation and integration demonstrated. Partial results for fragment-specific effective drag, density correction, long-horizon propagation and uncertainty. Physical density versus A/m separation, consistent SGP4 and regression superiority, complete untracked cloud evolution and operational collision probability remain unresolved. Do not conflate original full-force architecture with evaluated shared-timescale model. No claim that ESA risk messages validate linked propagator predictions.
- [ ] Proposed next milestone only. Test whether learned drag adds cloud-level value after phase averaging. Reuse same 120-day issue cohorts, three event groups, 30/90/180 days, 150 km primary with 50/300 checks. Compare SGP4, matched fixed-response dynamics, regression, shared ODE under fixed and uniform phase. Score common support and all-issued coverage separately. Include broad and tight catalogue windows, identical membership and survival sensitivity, per-event error and fixed-altitude ranking. Existing phase comparisons are controls, only missing matched physics and attribution contrasts need computing. Predefine margins and exclusion handling before scoring. No training or validation use. Stop if gains vanish against simple controls or hinge on one event or observation window. Then freeze claim table and reproduce from clean inputs. Reconsider an independent event only by separate explicit authorization and a locked eligible protocol. Paper deadline 28 February 2027.

### P1 + P2 lock | approved development replay before new scores
- [ ] Only four development populations at day 120, 2009 one group. Three clocks × 30/90/180 d. No refit, no validation, frozen R6.1. Compare SGP4, fixed recent response (same equations), zero-logit relaxation with no learned parameters, affine regression, shared Neural ODE. Fixed trajectory and uniform mean anomaly, identical 192 probes and 15 s/512 integration. Primary ±6 h matched valid GP arcs on intersection of all methods, 150 km, equal event/horizon mean count MAE at 90/180 d. Day 30 separate. Check RMSE, within-altitude rank, 50/300 km, ±1 and ±3 d, threshold exclusions, valid coverage, all issued totals with and without common centered survival weights, broader reference including late members and same recent-only fallback. Unknowns are not deaths.
- [ ] Practical attribution gate chosen for this development study, not significance. Require ≥5% lower primary MAE vs each simpler control, improvement in ≥4/6 cells per contrast, no event average >5% worse, no reversal under wider matching or >5% RMSE degradation. Require no within-altitude rank loss >0.02. Attribute phase separately within methods. No picking the best horizon, radius or support. Prior results already known. Correlated probes and folds are not replications.
- [ ] P2 regenerate states and reference arcs under new paths from prefix inputs, frozen weights and filtered historical archives. Verify identities, chronology, folds, numerical resolution, missing support, independent score recomputation and artifact hashes. Record defensible claims and stop if gates fail. No new validation or manuscript actions.

### P1/P2 replay audit in progress
- All five methods replayed from synchronized prefixes. New six-year filtered scan removed 388 conflicting epochs in the reference and fallback interval. Of 3,312 frozen prefixes, 16 contained a total of 18 ambiguous epochs. All 18 frozen pairs found exactly in raw archives with alternate orbit records, 17 differing B* too. Only one final epoch affected. These are development prefixes only. Keep primary unchanged and repeat dropping affected IDs as sensitivity. No retraining. Independent 5 s and 1024-point resolution replay in progress.

### P1 primary readout and P2 audit check
- Shared missed all four architecture gates. Phase averaging passed all five. Shared vs SGP4 changes sign on the 48-probe subgrid at both numerical resolutions. Investigate sampling by all four balanced phase shifts of this grid, removing each group and checking second-epoch references on identical support. These are robustness checks only, no new model selection. Check whether model differences concern phase or the phase-averaged geometry using paired exposure distances. Keep day 30 distinct.

### P1 completed | matched cloud attribution decision
- [x] research.p1_replay, p1_score, p2_reference, p2_conflicts, p2_verify and p2_sensitivity. Five methods, two phase assumptions. Tight matched 4,939/9,936 issued fragment-horizons, ±1 d 8,173 and ±3 d 8,429. Valid arcs across all horizons SGP4 9,048, constant 9,552, untrained relaxation 9,591, regression 9,590, shared 9,597. Support failures are not observed decay. Genuine comparison is conditional on common supported arcs.
- Equal-event 90/180 d at 150 km, ±6 h. Fixed phase → uniform phase MAE in orbit-average neighbor count. SGP4 0.007521 → 0.006231, constant response 0.007783 → 0.006071, untrained 0.007610 → 0.006075, regression 0.007989 → 0.006075, shared 0.007957 → 0.006080. Five of five phase gates passed, all six cells improved for each model. Shared RMSE fell 24.6% and within-altitude rank rose 0.334 → 0.446. Conditional aggregate exposure only, never Pc or deterministic conjunction forecasting. Uniform phase works as an expected-count estimator even though measured phase errors are not uniformly distributed.
- Zero of four architecture gates passed. Shared MAE 2.43% below mixed SGP4, only 3/6 wins, 0.46/0.57% at ±1/3 d. Removing Cosmos turns this into 0.065% worse. Shared 0.14% worse than matched constant, 0.07% worse than zero logits and 0.09% worse than affine. At 50 km SGP4 better, sparse support. No basis to declare a winner among the nearly tied matched models. No retraining, model swap or new default.
- Fixed-to-mixed phase effect persists after removing each family (shared 22.1–25.9%), excluding ambiguous prefixes (0.007933 → 0.006068), and on later GP reference (0.007402 → 0.005703). Later GP is not independent ground truth. Mean absolute shared-regression prediction difference falls from 0.005030 to 0.000051 after mixing, indicating most discrepancy concerns phase. Four balanced phase subgrids reverse shared/SGP4 ordering on one of four. The same subgrid shows reversal at 5 s/1024 and 15 s/512. Maximum cell MAE change with resolution 0.00001045. At 30 d shared worsens 0.009041 → 0.009520 overall, helps Cosmos only. Keep day 30 separate and show both estimates.
- Membership sensitivity at 90/180 d on all visible ±3 d GP with same recent-only SGP4 fallback. Shared mixed 0.014326 vs SGP4 0.011592. Same centered survival proxy on issued rows 0.012820 vs 0.013561. Ranking depends on inclusion and weighting. No unobserved population or calibration claim.
- [x] P2 claim triangulation. research.p2_claims checked all 289 passive and 303 precise evidence hashes, reaggregated orbit/range, Swarm, development attribution, 25 km screening and conditional breakup results. research.p2_area_check reproduced median and p90 for 120 stored-state comparisons. Synchronized 180 d common vs fragment-specific area (same initial drag and memory, separate area study) 5021.52 → 3102.77 km, 38.21% pooled reduction, 62.09% paired wins. Cosmos 10077.99 → 10312.89 km (+2.33%). Extra density calibration improves pooled sync median but worsens p90 by 149.36 km and original median by 2.67%. No independent physical A/m or density recovery. No cross-model inference from the area experiment.
- Freeze claims for development. Prefer exposure after phase averaging at 90/180 d, conditional fragmentation shape evidence and the area intervention as separate results. No general Neural ODE advantage, operational probability, continuous complete census or validation of long-lead conjunctions. Both shared and SGP4 recover 0/114 at 25 km after 180 d in the fixed conjunction replay. Do not open a reserve to settle a failed architecture gate.

### P2 complete | reproducibility and stopping decision
- [x] Fresh full second execution under results/p2-independent-replay-v1. All 149 comparable outputs identical (46 primary, 37 reference, 46 fine, 4 score, 2 verification and 14 sensitivity files, comparing NPZ arrays and decompressed CSV payloads). Per-run manifests verified. The first run also has the separate forensic conflicts.json. Maximum discrepancy with older replay fixed and mixed exposures was zero. Final regression suite 489 passed. This is same-environment inference reproducibility from frozen research inputs and saved weights, not independent replication, retraining or a bare public clone. Prior development outputs needed for equality checks. No hour-long jobs.
- Repeat from workspace with a new destination, e.g. PowerShell $env:PYTHONPATH='.deps' then $env:OMP_NUM_THREADS=1 then python -m research.p2_reproduce --replay results/p2-local-repeat-v2 and python -m research.p2_compare results/p2-local-repeat-v2. Read-only integrity check python -m research.p2_reproduce --verify results. Main decisions in results/p1-score-v1/gates.csv and results/p2-sensitivity-v1/primary.csv. Additional development checks in results/p2-claims-v1. Preserved every prior artifact.
- P1/P2 stop reached. No evidence supporting a new neural architecture or spending a reserve on a superiority claim. No training, model replacement, Git, manuscript, report, title or simulator updates. All validation events remain sealed and R6.1 frozen. Recommended next milestone is P3, integrating explicit long-horizon tracked exposure alongside short-lead screening, separate research models and clearly labelled limitations. P3 not started.

### P3 Odyssey | integrated milestone protocol
- [ ] Add on-demand exposure for the exact displayed tracked sample at 30/90/180 d, 192 probes, 50/150/300 km, paired fixed and uniform phase. Keep four animation models, include both P1 controls in analysis. Show eligibility, unavailable cases, survival sensitivity only with aligned local probabilities. Separate short-window screening from aggregate exposure. Preserve portable artificial labels and all existing features.
- [ ] Add opt-in conditional release based on held-event dispersion factors, keep original mass/momentum/energy constraints and legacy presets. Show selection and radar limits. No automatic retuning of live impacts or collision probabilities.
- [ ] Check development parity with P1, portable build isolation, errors, desktop and mobile UI, export, existing contact and Live Earth regressions. No sealed data, deployment, Git, paper or report edits.

### P3 Odyssey integration complete
- [x] Local simulator and portable Streamlit packaging now support Tracked cloud → Exposure. Same selected sample and clocks, 30/90/180 days from issue, 192 circular probes, 50/150/300 km, 15 s swept fixed paths and 512-point uniform-phase integration. Mean neighbors and fragment-seconds are sample occupancy, never collision probability or an untracked population estimate. Four original propagators remain animated with jump-to-day, two additional P1 controls are analysis only. Common IDs require all six valid, distinct from the five-method P1 GP-matched study. Also show all valid per method, unsupported IDs, a dashed probe plane, peak plane, separate development comparison, study and full-run JSON.
- [x] Local synchronized archive supports optional centered drag survival weights and expected remaining sample under seven historical weather paths. These are sensitivities with fixed geometry. Artificial portable histories never use real survival tables. No short tracking history is inferred for live satellites. Passes flag long-lead limitations. Original Live Earth, manual and automatic collision laws, risk sandbox, synthetic tracking and legacy breakup fits preserved. Breakup lab Transfer presets apply v3 seed 41 excluded-event early width ratios to controlled collision samples before energy capping. This transports a conditional scale to a momentum-balanced packet, not calibrated event yield or radar completeness. No new automatic contact scaling.
- [x] research.p3_parity on all four development populations, 96 fragments per sample and five P1 models over all three horizons. Valid ID checks, survival means, release factors and archived evidence matched. Maximum exposure discrepancy 5.0e-13 across 60 comparisons. Full study generation 3.73–4.10 seconds per population on this machine. results/p3-parity-v1.csv preserved.
- [x] 495 full tests, 35 isolated portable tests. Chrome desktop/mobile workflows passed for existing simulator, contact cascades, cached Live Earth, new exposure, weighting, JSON, day jump and transfer controls. Tested packaged app locally through Streamlit 1.69 with existing dependency directories, no remote changes. Live feed refresh and public hosted instance were not tested. Reproduction with research dependencies via python -m pytest -q tests and python -m orbital_lab.server. Local browser test via node orbital_lab/exposure_browser_test.cjs 8765 with playwright-core and Chrome. Portable via deploy/odyssey/publish.py --prepare with a new destination and node deploy/odyssey/check.cjs PORT portable on local Streamlit. No Git, hosting, paper, report, title or validation changes. R6.1 frozen and reserves sealed.

### P3 release and partner reproduction
- [x] Deployed portable P3 to the separate Streamlit repository (e2997c2), retaining the dated Live Earth fallback. 37 package tests passed. Hosted Exposure and Live Earth passed after wake and nested frame discovery. First cold exposure attempt timed out. Repeat before sign-off.
- [x] Added aggregate development replay for 3456 matched probe counts, nine gates, ten displayed MAEs and seed 41 preset cross-checks. Preserved negative results. Restricted inputs and validation data excluded. No model changes.
- [x] Verified public release 7dc10cb via isolated checkout and HTTPS GitHub clone with Python 3.11 isolated dependencies. Each passed 460 tests with 35 archive, data or weight-dependent skips. Both replays passed in the clone (16102 paired errors and 42 subgroups in the earlier replay). Streamlit packaging and local portable Chrome workflow passed. Full training and per-object reproduction still require authorized inputs.
- [x] Intermittent Streamlit stalls affected Exposure, reconstruction and encounter loading on different runs. Root cause unconfirmed. Demo e78e296 now retains the latest response per session, retries twice at 45 s intervals and releases the queue after 135 s. Checked missed and late responses, duplicate suppression, changed inputs, error invalidation, timeout and session isolation. 37 package tests passed again. Deployed Chrome checks confirmed the updated bridge, Exposure and full lab including cascades, reconstruction, controlled encounters, exports and mobile layout.
- [x] Hosted Live Earth showed 16976 matching on CelesTrak backup fetched 2026-12-28 05:46 UTC. Direct refresh unavailable. Catalogue positions are estimates. Public local setup needs first feed access. R6.1 frozen and remaining validation events sealed.

### Odyssey custom scenarios and engine comparison · local only
- [x] Accept timestamped inertial state or instantaneous RTN offsets, finite input bounds and explicit physical assumptions. Verify impact and miss without forcing contact.
- [x] Add component separation and directional partial release. Check total momentum including recoil, mass, cone and energy limits. Keep isotropic and forced modes.
- [x] Reuse swept contacts and bounded cascades in fleet and Live Earth. Preserve tracked screen-only limits and catalogue sample disclosures.
- [x] Compare eligible engines on the same clock, export paths and demonstrate model availability limits. Require automated browser and numerical regression checks. No new model training, validation access, deployment or Git changes.

- [x] Implemented Scenario studio on existing /run. Added timing, arbitrary incoming XYZ or RTN state, optional perturbations, detach, directed cone, vector impact, engine comparison, pass deltas, contact timeline and reproducible exports. Existing shortcuts retained. See Odyssey-Guide.md.
- [x] Repaired truncated incoming intervals at 120 km, variable catalogue step screening, remaining cascade time and the short-segment sibling exclusion. Rechecked 508/508 development and 48/48 staged package tests. Desktop and mobile custom, original lab, offline Live Earth and exposure browser workflows passed with development inputs.
- [x] Added python -m orbital_lab.offline_browser using the existing Node and Chrome setup and 1102 artificial catalogue rows. No network catalogue, validation or Git operations required. Deployment remains unchanged.

- [x] Final local portable check passed all four Chrome workflows with the staged model package, local web interface and isolated artificial Live Earth catalogue. No hosted update or external feed verification in this milestone. R6.1 remains frozen and validation remains sealed.

### Reusable demonstrations · local
- [x] Add a local JSON importer, example library, editable downloads and replay controls. Use the same physical engine and existing packaged simulator, with no external fetch or validation data.
- [x] Verify file validation, custom orbits, collision vs miss, separation, repeatability, browser upload, restoration and portable packaging.

- [x] Added five portable odyssey/1 inputs under orbital_lab/web/demos, browser preview, upload, session library, input download, satellites-only mode and full restart. Documented the format in Odyssey-Guide.md. Synthetic ECI numerical propagation only. Files describe initial conditions, never scripted contact outcomes.
- [x] Controlled case measured 3.99988 s to first contact, 48 sampled pieces. Changing only the normal offset to 0.1 km yielded a 99.9996 m miss without contact. This verifies software behavior, not physical prediction accuracy.
- [x] 525 development and 65 staged-package tests passed. Five local Chrome workflows passed, including edited file reimport, invalid file rejection, mobile layout, original lab, custom controls, synthetic Live Earth and exposure. No Git, remote deployment, sealed-event or R6.1 changes.

### Scenario studio and demonstration release
- [x] Merged simulator changes into the separate private deployment while retaining backup catalogue, historical replay and cloud transport. Private package passed 67 tests. Pushed a9a6212. Hosted component loaded with the new library.
- [x] Verify remote clone, isolated dependencies, offline workflows and hosted interactive checks. Validation inputs excluded.

- [x] Released d45fdb5 and 18f1509. HTTPS GitHub checkout, new Python 3.11 environment, documented requirements and local Playwright 1.62.1 installation passed pip check. 490 tests passed and 35 requiring local archives, inputs or trained weights skipped. Both aggregate replays passed. The package built from this clone passed 65 tests. Offline browser tests passed for five workflows plus bridge queue recovery.
- [x] Initial hosted component loads showed new controls but both demo and custom requests returned input errors. A backend/UI mismatch was suspected. Triggered a rebuild with private 27a6814 and added allowlisted input error messages. Hosted Chrome workflows then passed for demo library, custom studio, Live Earth, exposure and full lab. Verified editable JSON round trip, invalid inputs, contact timeline, cascade, five-engine comparison, reconstruction, encounter export and mobile layout. Some cloud requests took tens of seconds. Streamlit shell analytics/account requests returned 403/404 while simulator controls worked.
- [x] Hosted Live Earth used CelesTrak backup fetched 2026-12-28 05:46 UTC, with 16976 matching on the tested view. Direct refresh reported network offline. Public local Live Earth still needs initial feed access. Built-in examples and isolated simulated catalogue tests work offline. No sealed event access, training changes, paper or report edits.

- [x] Final hosted custom run executed from the fresh clone. Verified the absolute inertial state, all 12 one-axis perturbation paths counted in the sensitivity export, custom contacts, comparison playback and Live Earth branches. Sensitivity is not calibrated collision probability.

### U1–U7 · Odyssey engineering only · local execution
- [x] U1–2 One importer for user and sample files, manual state updates and events. Require explicit frames, units, epochs, catalogue identity and source provenance. No silent substitution of missing catalogue data.
- [x] U3–4 Screen independent arrivals, replacements and release packets against the eligible catalogue. Re-screen surviving simulated objects after contacts, exclude consumed originals, report coverage and respect finite budgets. Preserve negative/near-miss outcomes and distinguish sensitivity from probability.
- [x] U5 Consolidated assessment, reference versus supplied state, marked encounters with time navigation, event chronology and export. Retain previous workflows.
- [x] U6 Identify numerical 120 km crossings. Evaluate an explicitly conditional intact-body descent envelope with documented assumptions. No survival probability, operational ground prediction or casualty estimate.
- [x] U7 Test controlled hit/miss/replacement, catalogue refresh, validation failures, packaging and browser regressions. Stop at validated engineering scope. No Git, deployment, training, research code, new data studies or sealed inputs.

**U1–U7 local engineering acceptance** — 539 tests passed in the workspace, 79 passed in a separately staged portable package (overlapping suite), and six offline Chrome workflows passed with a 1,102-object artificial catalogue. The final sampled-survivor change was checked by both Python suites after the browser run. Reproduce with `python -m pytest -q tests`, `python -m orbital_lab.offline_browser` and `python deploy/odyssey/publish.py --prepare .repro-odyssey-verify-new` followed by the test command inside that new directory. Use the Python 3.11 simulator environment, Chrome and Playwright as described in Odyssey-Guide.md.

Local only. No live-provider reliability or hosted deployment test in this phase. No Git, publication, training or validation changes. R6.1 remains frozen and all sealed events stay sealed. Use Import data or Add / update, then Inspect results. Screening and intact-body descent are engineering scenarios only.

### Odyssey U1–U7 release verification
- [x] Public simulator aca08a6 and expanded browser checks 51198e6. Private demo 9e49e44 followed by af34951 to rebuild the Streamlit backend after the new UI received “Unknown settings” from the previous Python process. Retained private backup and replay behavior. For future protocol changes, update the deployment manifest revision alongside the component.
- [x] GitHub HTTPS clone with a fresh Python 3.11 environment installed requirements-research.txt and passed pip check, 504 tests and research.replay_p3. 35 tests skipped on the public clone. The six artificial-catalogue Chrome workflows passed there. Private package passed 81 tests including backup and replay. Bridge retry tests passed.
- [x] Hosted Chrome passed operations, demo, custom, portable exposure, live and lab workflows. Tested imports including GP, Cartesian CSV, OEM and CDM review, replacement, directional release, independent arrival, entry map, exports and playback. Direct refresh reported network offline. Live Earth used its labelled CelesTrak backup fetched 2026-12-28 05:46 UTC. For the replacement and release, 16,980 eligible after excluding the selected ID, five unavailable, 16,975 screened. Corrected the test to distinguish eligible records from finite playback states. No operational reliability inference. No sealed validation inputs or frozen result changes.

### Odyssey timeline and event log · local only
- [x] Orange markers show pair identity, separation, speed, time and window-edge or simulated contact context. Keyboard focus, hover and tap supported. Neighbouring ticks cycle through the grouped passes. Kept the 30-pass marker budget and separate scrub track.
- [x] Expandable journal follows the playhead across generations and retains the latest 200 visible entries. Earlier activity is reconstructed on rewind. Distinguish unavailable trajectories, descending crossings, close passes and simulated contacts. Synthetic breakup uses the object count when release-law metadata is absent.
- [x] Verified controlled 50 m pass, two-stage cascade, rewind, all six offline Chrome workflows and a separate 390 px touch and keyboard test. Portable package tests passed (79) and final bundled timeline asset matched the local module. No remote changes or validation access.

- [x] Local Odyssey timeline follow-up. Replaced the ambiguous double tick with a count and a grouped hover list. Moved the behind-Earth and outside-domain messages into the upper HUD and positioned the relative scale, inset and labels above the actual footer. Verified a controlled two-pass cluster, repeated selection and label separation at 1400 px and 390 px in Chrome. Main simulator browser regression passed. No deployment or validation changes.

### Odyssey · staged fuel tank rupture
- [x] Added tank.json through ordinary Import data. Three fictional orbits, seed 4, 48 sampled pieces per release. Aster-1 directed release at 255 km represents a hypothetical tank failure. No thermochemistry or pressure vessel model. The two synthetic crossing orbits were constructed from propagated fragment paths. Playback selects the lighter parent of each resolved impact and shows mass, distance and time remaining.
- [x] F-015 (97.11 kg) strikes Birch-2 at 180 s. Descending 120 km crossings include F-019 around 543 s. G1-F-006 (16.88 kg) strikes Cedar-3 at 1080 s. Both impacts generate new clouds. 80 numerical crossings in the hour, no survival inference. Perturbing only Birch-2 by 100 m in X removes both impacts, perturbing only Cedar-3 removes the second, satellites alone have no contact. 29 targeted tests, 80 portable tests and six offline browser workflows passed. Local only, no research or sealed data changes.

### Odyssey hosted cascade and timeline verification
- [x] Public 49fef1b and private 6b4a1a4 deployed. Private package passed 82 tests. Hosted operations and lab browser suites passed. Automatic playback followed F-015 and G1-F-006 through both contacts, with 80 simulated atmospheric entry rows. The grouped marker listed three passes. Verified cycling, near-miss details, event log rewind and clearance of the visibility note. At 390 px, the deployed component passed touch cycling, tooltip bounds and dismissal. The initial mobile check timed out looking up the iframe by title, then passed using the component URL. Live Earth used the dated backup during the check. The staged cascade runs from file inputs alone. No research or validation changes.

### Odyssey full run map · local
- [x] Added a static world map beside Inspect results with Earth-rotating playback tracks across segments, numbered collisions, close approaches, 120 km crossings, searchable events, location grouping, layer toggles and PNG export. No trajectory recalculation or playback advance. Only playback objects have complete tracks. Relative-clock longitude is illustrative and entry markers do not imply landing sites.
- [x] Confirmed both collisions, 80 entries and 239 pass records for the staged cascade. Verified marker hover, nearby list, search, PNG download, return without changing time and widths of 1420 and 390 px. All six local browser workflows and 80 portable tests passed. No Git, hosted, research or validation changes.

### Odyssey camera and map navigation · local
- [x] Focus is now a perspective camera pinned to the selected state, using the original Odyssey.html local vertical, east and north approach. Drag rotates around the body. Relative retains the previous grid. Expanded normal globe zoom to 64× and added full-run map zoom to 64× with cursor anchoring, pinch, drag, keyboard and Fit world. PNG uses the current viewport.
- [x] All six local Chrome workflows passed. Dedicated camera checks verified a centred marker through motion, rotation, reselection and a close view. Tested two-touch gestures on globe, Focus and 390 px map, collision picking after zoom, pan, reset and PNG export. Zoom changes only presentation. No hosted, Git, research or validation changes.

### Odyssey hosted verification · 31 December 2026
- [x] Published the full run map and camera update to the demo repository (1dcb184). All 82 demo package tests and four hosted Chrome workflows passed (camera, operations, lab and Live Earth).
- [x] Verified both staged collisions, 80 atmospheric crossings, 239 pass records, hover and selection after zoom, search, pan, Fit world, 1800 × 1050 PNG export and return to review. Checked 64× limits, touch zoom including 390 px map, pinned rotation, playback, reselection and Relative/Home controls.
- [x] Live Earth kept ISS and Hubble centered using the labeled 28 December CelesTrak backup. Direct refresh was unavailable. No research results or sealed events touched.

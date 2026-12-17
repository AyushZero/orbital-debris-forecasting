# Research protocol and claim boundaries

## Question for the paper

How well does a density correction learned from other debris clouds transfer to a held-out cloud when each object has only an initial tracking prefix? Compare with a fixed-force forecast and with the last available SGP4 fit. The registered project title can stay. A defensible paper would contribute a reproducible transfer test and an analysis of failure modes, including a negative result if the correction fails to transfer.

### Closest work found in the December update

Camporeale's November 2026 Neural Density Model preprint already describes fitting a spatial correction and ballistic coefficients together from orbital decay, supported by calibration spheres and accelerometer observations. Izzo, Acciarini and Biscani already placed differentiable learned density inside orbital propagation. Both assessments here use the authors’ abstracts. Read the full methods and check for revised versions before submission. Drop any standalone priority claim about joint density and drag inference. The specific held-out event, data availability and forecast protocol are the distinctions to test. [Camporeale](https://arxiv.org/abs/2611.02103) · [Izzo et al.](https://arxiv.org/abs/2405.19384)

## What was fixed, and when

- The original pilot was fixed before its gate was evaluated. The first three catalogue IDs per cloud in SHA-256 order form the pilot. The primary metric is paired 30-day position error in km with weather persistence. The declared gate compares the two medians. Report individual differences as well. Cosmos-1408 failed the pilot gate.
- The 30-day persistence extension was designed after the original pilot. It freezes the pilot weights, excludes the original test IDs, and takes the next 64 hash-ranked tracks each for Fengyun and Cosmos-1408. After those results, we added a joint 2009 holdout with 32 additional tracks per parent and a model trained entirely on the other events. These are supplementary checks of sample sensitivity. Do not label the work preregistered or claim independent event replication.
- Supplementary SGP4-only checks use all tracks with eligible prefixes. One- and seven-day diagnostics use tolerances of six and twelve hours. The original 30-, 90- and 180-day comparisons allow one day either side. The nearest epoch is used, with the earlier epoch winning ties. Each prediction runs to the actual observation epoch. Check matched IDs and epochs before model comparison.
- Each prefix ends at the last fit in the first 14 days after the first accepted observation. It needs at least three points across at least seven days. Elapsed time since breakup therefore varies. A GP epoch is an approximate availability time. The archives lack the publication timestamps needed to reconstruct exactly what an operator knew. Restrict claims to retrospective catalogue experiments.
- The regressor currently shares parameters over the training clouds. During evaluation it reads local features without assimilating the other held-out fragments. A held-out cloud adaptation claim would require another explicit prefix-only estimator and ablation.
- For figures, report time horizons, units, the number selected, the number scored and any missing or failed cases. Compare fixed, learned and SGP4 on the identical intersection and retain each model’s full failure counts. The difference of medians and median paired difference are distinct quantities. A negative learned-minus-fixed difference favours the learned variant.

## Evidence and outstanding decisions

| Issue | Current evidence or control | Requirement for a stronger claim |
|---|---|---|
| Dependence across clouds | Iridium and Cosmos-2251 share an event. Treat the joint 2009 holdout as the event test. | Report 2007, joint 2009 and 2021 as three events. Keep the two single-parent folds as diagnostics. Never count the joint fold twice. |
| Temporal leakage | The held-out split prevents ID overlap. Some training events are later than the test event. | Describe cross-event transfer. For chronological generalisation, train only on earlier events with all development choices frozen before evaluation. |
| Observation loss | The raw-to-clean report covers membership, short prefixes, duplicates and empty tracks. Coverage varies sharply by horizon. | Distinguish administrative truncation from disappearance, decay and sparse cadence. Compare complete-window estimates and quantify selection by altitude and activity. |
| Catalogue uncertainty | TLE fits are noisy proxies with unknown fit windows. SGP4 is both a comparator and the mapping used to construct labels. | Describe agreement with later catalogue fits. Independent precision ephemerides would be needed for absolute accuracy claims. |
| Physical plausibility | The original Transformer produced two Earth-interior forecasts. The raw SGP4 reference includes extreme extrapolations. | Publish raw errors plus the existing 120–2,100 km domain sensitivity and failure rates. Endpoint filters cannot detect all intermediate exits. |
| Density versus A/m | Synthetic products fit under multiple decompositions. A known anchor restores scale in the fixture. One real prefix fit hit a bound. | Fit an external anchor only where the altitude and period overlap. Report effective parameters elsewhere. The EVOLVE size prior requires a size and selection model. |
| Force approximations | Fixed Cd 2.2, Cr 1.3, spherical reference radius, cylindrical shadow, J2, third bodies, and daily averaged atmosphere. Pointwise and averaged first-orbit drag differ. | Compare independent force implementations, characterize long-horizon step convergence, assess radiation and drag parameter sensitivity. Inspect phase, radius and cross-track errors before attributing changes to density. |
| Weather | Persistence uses prior completed days and freezes inputs. Recorded weather is retrospective. Five flux dates use causal fills. | Stratify by solar activity and storm conditions and keep the retrospective results distinct. Archived operational forecasts would test deployment realism. |
| Statistical uncertainty | Five seeds quantify optimizer variability. Object bootstrap intervals are conditional on one event and fixed model weights. | Keep within-event and between-event variation distinct. With three events, avoid a population-wide significance or calibration claim. Validate any prediction interval against empirical coverage. |
| Model selection | Pilot network training used up to two observed arcs per training ID each epoch. The direct and boosted baselines used at most eight labels per horizon. | Use a larger development cohort, control tuning effort and document training examples, compute and parameter counts. Keep a locked evaluation split before changing the method. |
| ESA | The anonymised risk check assumes common axes and a diameter convention. Many labels sit at −30. | Keep as an exploratory appendix until covariance rotations and risk censoring are resolved. It cannot validate trajectory uncertainty. |
| Data rights and reproduction | The folder contains Space-Track inputs and derived analysis. | Check the [account agreement](https://www.space-track.org/auth/createAccount) for any required approval before external publication or transfer. Record archive checksums, code, access instructions and permitted reproducibility material. |

## Alternatives retained for review

Changing to a seven-day primary horizon after seeing the pilot would change the research question. Keep shorter horizons as diagnostic endpoints. A fresh breakup simulator, learned collision risk, SDE and CDE extensions require different labels or additional validation. Reconsider them after the core comparison. Satellite-specific density or a per-cloud fit could improve in-sample results but requires a clearly declared adaptation budget on the held-out prefix. An uncorrected SGP4 baseline remains essential even if fixed-drag numerical integration performs poorly.

## Reproduction checklist

From the project root set PYTHONPATH to .deps on this machine. Run the following in order after the original pilot manifests and weights exist. For a fresh installation use requirements.txt and requirements-research.txt. The extension refuses different inputs under the same output path.

```powershell
python -m research.catalogue_reference
python -m research.domain_audit
python -m research.duplicates
python -m research.selection_audit
python -m research.coverage_plot
python -m research.extension cosmos1408
python -m research.extension fengyun
python -m research.event2009
python -m research.matched_report
python -m research.verify_stage
python -m research.paper_tables
```

Read [execution notes](EXECUTION_NOTES.md) for measured values and [the live task file](TASKS.md) for remaining work.

## Additional exploratory studies

See [SGP4 study](SGP4_STUDY.md) for algorithms and reproduction order. The original fixed versus density experiment remains unchanged. The SGP4 correction branch was requested after those results. Its 30-day endpoint and event holdouts were recorded before fitting. We introduced the multi-TLE constrained correction after seeing transfer errors. Same-event adaptation followed, with 90 days chosen after inspecting cohort counts, and sensitivity at 60 and 120 days. These are cutoffs since breakup, distinct from the 30-day lead. The cumulative drag estimate followed frequent short-arc boundary hits. The additional 64 Cosmos-1408 IDs were selected after inspecting the event comparison. Findings are exploratory and share underlying data. They do not constitute multiple independent confirmations.

Before a confirmatory run, lock an untouched event or future time block, decide how unavailable predictions count, predefine a useful margin and when to abstain from correction, and compare to a simple bias fit and raw SGP4. Use an independent density or known-area reference for physical calibration. Confirm the full-text literature review and distribution permissions before publishing.

## Seed-0 ablation and new-event validation

Keep the original pilot training budget and the order in TASKS.md. Use python -m research.finish_pilots to resume the ten encoder and joint jobs from their existing receipts. The script checks training records, model settings, area values, forecast epochs, errors and both weather reports before advancing. The single-parent tests are diagnostics. They share a breakup with one of their training clouds.

For area distributions and the original 192 supplementary objects, run .\research\encoder_queue.ps1 with the local .deps available. Run python -m research.area_control after the supplementary scores exist to substitute the median area computed from the original eligible training prefixes for each fitted model. This keeps the density branch fixed. The log-offset saturation diagnostic is |offset| ≥ 2.95 on a ±3 scale. Read coverage.csv for failures in each arm, including when both failed. The individual_failures field in area-control.csv counts only failures where the control produced a score.

Regenerate the internal matched tables with python -m research.ablation_paper internal. See [the additional-event protocol](TRANSFER_PROTOCOL.md) for the 2021 and 2022 cohorts and [the risk study](RISK_STUDY.md) for the separate mission classification task. After the risk study and external controls exist, run python -m research.verify_controls to check their score and classification counts. No operational risk or absolute density claims are supported.

## Repeated fits and effective drag

Use [the replication supplement](SEED_AND_ENCODER_STUDY.md) for the five-seed order, training split, fixed controls and reproduction commands. Keep the original 30-day gate separate from all later diagnostic comparisons. Report all five fitted seeds, missing labels and integration failures. Within-event resampling preserves pairs. It conditions on the training set and common weather. Use the multiplier control to isolate the learned correction and the constant-area control to test the entire fragment-specific pipeline. Any new hyperparameter choice requires new evaluation data for confirmation.

## Adaptive SGP4

Read the [frozen design](ADAPTIVE_SGP4.md) alongside [changes and results](ROLLING_RESULTS.md). A global clock check excluded three nominal calibration windows before fitting. Absolute B-star ranking and one-variable radii are exploratory controls. Future confirmation should include these controls from the start. Keep a new event separate from all development and calibration.

## H06–H08 confirmation

Read the [group rules and NASA sources](CONFIRM_PROTOCOL.md), [held-back test design](BSTAR_PLAN.md) and [interpretation](CONFIRM_RESULTS.md). The restricted selector without learned position corrections is a post hoc diagnostic. Treat all four launch groups as previously examined in subsequent experiments.

## Calendar study

Read the [frozen design](CALENDAR_PROTOCOL.md) and [results](CALENDAR_RESULTS.md). Keep the separate historical benchmark isolated from the original models. The H10 group recalibration follows outcome inspection and needs a new test period.

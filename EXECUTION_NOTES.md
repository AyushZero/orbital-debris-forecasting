# Execution evidence for the first review

## E02 public inputs and ESA comparison

The public sources are in data/raw with hashes in [provenance](data/raw/provenance.md). The five missing observed solar flux values inside the study windows were filled from the latest observation at most two days earlier. The original file and the observed geomagnetic values were preserved. No daily gaps remain in the four specified study windows after this policy. [GFZ audit](results/gfz-audit.json)

The labelled ESA training file yielded 162,634 records, 103 columns and 13,154 distinct events. Eleven lacked a nonnegative time to closest approach. The latest eligible CDM for each remaining event was evaluated. Rebuilt target and chaser covariance determinants matched the recorded determinants in the three checked examples. That comparison checks reconstruction from sigmas and correlations. The covariance axes still need to be verified before summing the two matrices.

| ESA comparison | Events | Median absolute log10 difference |
|---|---:|---:|
| All eligible events, raw log10 values | 13,143 | 168.354 |
| Reference above −30 | 4,813 | 0.465 |
| Sensitivity with predictions floored at −30 | 13,143 | 0.000 |

The reference has 8,330 values exactly at −30, so the zero median under flooring reflects the mass at that value. The rare-event tail is evaluated in log space. The original first pass with 5,992 unresolved events is retained. Both comparisons assume compatible RTN axes and that the target and chaser spans act as diameters. ESA's schema describes the size and chaser minimum diameter without establishing the exact combined-radius convention. A standard CDM can have separate local axes for the two objects. The results are an exploratory check of contemporaneous CDM risks. [ESA schema](https://kelvins.esa.int/collision-avoidance-challenge/data/) · [NASA CDM frame guidance](https://www.nasa.gov/wp-content/uploads/2026/08/ca-handbook-volume2-nasa-sp-20205011318-rev2-vol2.pdf#page=92) · [ESA audit](results/esa-audit.json)

## E04 preliminary numerical checks

Synthetic 420 km-class initial state with real GFZ inputs, fixed drag and all implemented forces. Using both hemispheres in the density quadrature matters because orbital latitude changes sign. The values below measure differences between integrator settings.

| Simulated time | 60 s vs 30 s position difference | 30 s vs 15 s position difference |
|---|---:|---:|
| 6,000 s | 0.010 m | 0.002 m |
| One day | 0.287 m | 0.004 m |
| Three days | 1.179 m | 0.306 m |

The 60 s run took 12.7 s after atmosphere setup. Pointwise NRLMSIS density along the first orbit was 0.452–1.018 times the orbit-averaged profile, with median 0.745. That ratio compares density samples. The orbit change caused by a pointwise force model remains to be measured, alongside tracked-state accuracy. [Physics fixture](results/physics-fixture-summary.json)

## E06 preliminary identifiability check

Five synthetic fragments had different known A/m values and received the same activity-dependent density correction. Five least-squares restarts fit noisy drag-induced velocity changes. The unanchored runs achieved essentially identical losses with widely differing absolute density scales. When the first fragment's true A/m was supplied, all five runs recovered a scale of 1.372 for a true value of 1.400. This uses an idealized drag-exposure calculation. It still needs a full trajectory test and an anchor with defensible altitude and seasonal overlap. [Synthetic run](results/identifiability-fixture.json)

TU Delft's accelerometer-derived thermosphere products are a candidate independent scale check. Match dates, geodetic heights and coverage and quantify any altitude extrapolation, especially for the higher study clouds. NASA EVOLVE 4.0 provides characteristic-length-dependent A/m distributions. For a tracked-sample prior, account for size uncertainty and catalogue selection when marginalizing over characteristic length. Treat the 0.02 m²/kg reference as a pilot setting until that prior is calibrated. [TU Delft density products](https://thermosphere.tudelft.nl/) · [NASA EVOLVE 4.0 paper](https://www.sciencedirect.com/science/article/pii/S0273117701004239)

## E03 Space-Track import and coverage

Imported 2,012,985 selected TLE rows from six annual archives. The processor kept 1,791,978 unique states, removed 220,460 duplicate object–epoch rows and excluded 547 other rows outside the final eligibility window. No SGP4 error rows were reported. A total of 1,812 selected SATCAT objects had no usable in-window track. The five name and launch ambiguities were labelled as rocket-body debris in SATCAT and kept outside the four spacecraft clouds.

| Cloud | Usable tracks | 30-day labels | 90-day labels | 180-day labels |
|---|---:|---:|---:|---:|
| Fengyun-1C | 2,375 | 1,561 | 1,552 | 1,518 |
| Iridium-33 | 511 | 366 | 348 | 352 |
| Cosmos-2251 | 1,227 | 888 | 835 | 796 |
| Cosmos-1408 | 1,783 | 1,388 | 965 | 588 |

The bulk pass interpolates Astropy frame rotations and their derivatives on a 30-minute grid. Compared with direct per-epoch Astropy on 7,139 staged states, the maximum difference was 0.178 mm in position and 0.000658 mm/s in velocity. A second check covered 35,868 states across 85 saved tracks. The supplied Cosmos-1408 archive ends in December 2022. Of the eligible origins, two 90-day and nineteen 180-day label search windows could extend past that boundary. The preselected pilot stays inside the supplied coverage. Complete the full nominal window or explicitly account for censoring before reporting the larger cohort. [Flow table](results/space-track-flow.csv) · [Frame validation](results/frame-grid-validation.json) · [Boundary audit](results/import-coverage-edge.json)

## E04 tracked-orbit checks

The independent SGP4 code path and direct Astropy conversion matched the prepared initial positions within 0.015 mm on four tracks. At the roughly three-day target, the 60 s and 30 s predictions differed by 0.45 to 4.39 m. Errors against later catalogue fits spanned about 9.6 to 1,039 km for these diagnostic examples. That spread includes track-specific dynamics and observation-fit differences. Cosmos-2251 lacked a qualifying near-one-orbit label under the selection rule, so its comparison uses the one- and three-day labels. The optional compiled forward solver agreed with the reference to within 2 micrometres at the checked epochs. This applies to the measured spans and tested settings. [Compiled solver check](results/compiled-validation.json)

## E05 fixed-drag pilot

The preselected three-object Cosmos-1408 cohort gave 2, 1 and 1 usable labels at 30, 90 and 180 days. Median persistence errors were 7,811 km, 13,571 km and 11,872 km respectively. The forecast can have a large along-orbit phase error across these horizons. The very small labelled sample limits interpretation. Both weather scenarios completed without an integration failure. [First-review notebook](research/first-review-pilot.ipynb) · [Persistence plot](results/pilot/cosmos1408/seed0/fixed/pilot-persistence.png) · [Observed-weather plot](results/pilot/cosmos1408/seed0/fixed/pilot-observed.png)

## E06 trajectory recovery

The five full synthetic trajectories recovered the drag products under 1 m position noise. Fixing the known A/m of one synthetic fragment yielded a scale of 1.40002 for a true value of 1.400. Alternative decompositions of the same drag products retained the same predictions in the drag-only scale experiment. The real prefix-only least-squares diagnostic improved the in-prefix loss for three preselected fragments, with one fit at its upper search bound. These are effective parameters. Independent density calibration and a population-aware A/m prior remain open. [Trajectory recovery](results/identifiability-trajectories.json) · [Prefix fits](results/pilot-prefix-least-squares.json)

## E07 density gate

The density-only model took 34 optimizer updates. Both models completed exactly the same eligible cases. The 30-day persistence median was 8,220 km for density-only versus 7,811 km for fixed drag, so the predeclared pilot gate failed. The observed-weather 180-day result is one object and is highly sensitive to phase. In fixed-drag persistence, the reference-plane phase differences ranged from 22 to 167 degrees across the scored cases while orbital radius differences were 11 to 65 km. Retain the predeclared position metric and add phase and radius diagnostics when planning the next evaluation. [Paired gate report](results/pilot/cosmos1408/seed0/summary-persistence-fixed-vs-density.json) · [Fixed-drag phase diagnostics](results/pilot/cosmos1408/seed0/fixed-phase-diagnostics.json)

## E08 auxiliary comparisons

The last-prefix SGP4 fit gave median errors of 5,361 km at 30 days, 11,302 km at 90 days and 9,808 km at 180 days, on the same 2, 1 and 1 matched cases. Refitting effective A/m on each object's prefix worsened the persistence 30-day median by 1,777 km despite improving the in-prefix errors. Removing solar radiation pressure and third-body gravity changed the fixed 30-day persistence median by about 6 m in this pilot. The boosted residual and direct Transformer trained on only seven or eight labelled training fragments per horizon. The Transformer predicted an Earth-interior radius on its only 90-day and 180-day cases. Its chord error needs to be interpreted alongside physical validity. [SGP4 baseline](results/pilot/cosmos1408/seed0/sgp4-comparator.json) · [Prefix holdout](results/pilot/cosmos1408/seed0/prefix-least-squares/summary.json) · [Force ablation](results/pilot-j2-drag/cosmos1408/seed0/fixed/paired-ablation.json) · [Sequence comparisons](results/pilot/cosmos1408/seed0/sequence-comparators/summary.json)

All four pilot variants finished with zero integration failures and the same label counts. Persistence median position errors in km were as follows.

| Horizon | Matched objects | Fixed drag | Density only | Encoder only | Joint |
|---|---:|---:|---:|---:|---:|
| 30 days | 2 | 7,811 | 8,220 | 8,448 | 8,942 |
| 90 days | 1 | 13,571 | 12,711 | 10,854 | 3,709 |
| 180 days | 1 | 11,872 | 12,554 | 8,798 | 10,003 |

The one-object gains at longer horizons are exploratory. All learned variants gave worse median errors at the primary 30-day horizon in the pilot. Use fixed and SGP4 comparators and report phase and radius errors alongside 3D error in the next validation plan. [Persistence results](results/pilot/cosmos1408/seed0/summary-persistence.json) · [Observed-weather results](results/pilot/cosmos1408/seed0/summary-observed.json)

## E09 baseline readiness

Seed-0 fixed drag completed all four single-cloud holdouts and the joint 2009 holdout in both weather modes. Persistence comparison counts at 30, 90 and 180 days were 2/2/3 for Fengyun, 3/2/2 for Iridium, 3/3/3 for Cosmos-2251, 2/1/1 for Cosmos-1408 and 6/5/5 for the combined 2009 holdout. The labelled cases are too few to support a comparative conclusion. Learned pilot variants took about 6–7 minutes each on this CPU at a limit of three objects per cloud. [Fixed-grid summary](results/pilot/fixed-seed0-grid.json) · Job queue (local)

## E09 catalogue benchmark and validity checks

Reconstructed all 5,143 eligible initial states independently from their original GP records. The largest position difference was 0.181 mm. At 30 days, 4,202 SGP4 forecasts scored, 940 had no matching label and one returned an error. At 90 days a few numerically extreme trajectories distorted the raw mean. We retained the raw values and also reported a two-endpoint altitude restriction. Only 633 of 220,460 duplicate rows differed numerically in the motion fields used by SGP4. Reversing source priority affected two 30-day SGP4 scores. The maximum absolute change among them was 0.857 km.

[All reference scores](results/catalogue-reference/summary.csv) · [Domain sensitivity](results/catalogue-reference/domain-sensitivity.csv) · [Duplicate sensitivity](results/catalogue-reference/duplicate-sensitivity.json) · [Selection audit](results/catalogue-reference/selection.csv) · [Coverage figure](results/catalogue-reference/coverage.pdf)

## E09 held-out event pilots

Seed 0 learned density completed 36 updates for Fengyun and 22 for the joint 2009 collision. The 30-day persistence medians in km were 386.14 fixed and 385.38 learned for Fengyun (two pairs), and 393.02 fixed and 388.65 learned for 2009 (six pairs). E07's original Cosmos-1408 gate remains a failure. These small pilot scores motivated the supplementary frozen-model study described in RESEARCH_PROTOCOL.md.

## E09 frozen-weight follow-up and E10 manuscript

Of 192 additional objects selected by ID hash, 30 lacked sufficient prefix history, 25 lacked a nearby target and one failed in both numerical integrations. On 136 identical 30-day cases under persistence, density beat fixed on 107 and SGP4 on 21. The median paired learned-minus-fixed errors were −6.55 km for Fengyun, −5.68 km for 2009 and −128.57 km for Cosmos-1408. SGP4 had the smallest median in every event. The original pilot failure stands. This follow-up used the same seed-0 weights and cannot establish generalization to a new event. The 2009 set includes 32 additional IDs per parent before exclusions.

[Figure](results/extension/three-events-30d.pdf) · [Fengyun](results/extension/fengyun/n64/three-way.csv) · [2009 collision](results/extension/both2009/n64/three-way.csv) · [Cosmos-1408](results/extension/cosmos1408/n64/three-way.csv) · [Verification counts](results/extension/verified.json) · [Review notebook](research/first-review-pilot.ipynb)

Run python -m research.paper_tables to check saved comparisons and refresh the marked results block in the internal draft. The [protocol](RESEARCH_PROTOCOL.md) describes the order and interpretation. For duplicates use duplicate-sensitivity.json. The preliminary duplicate-check.json only compared text and is superseded.

## S01–S08 research extension

See [methods](SGP4_STUDY.md), internal manuscript and [comparison plot](results/sgp4-hybrid-v1/comparison.pdf). The 30-day SGP4 correction comparison covers 4,202 objects. The day-90 same-event check covers 1,017 later objects from that population. The area comparison is a separate 134-object intersection and the follow-up has 43 scores. Never sum these as independent cohorts. All 39 transfer and pooling models and 18 local regressors replayed. The earlier raw 90-day SGP4 outlier persisted. One 7.63 mm floating-point difference at 42.85 billion km required relative tolerance in the baseline reconstruction.

Both diagnostic parent pilots had 34 training updates and zero failed training arcs. Persistence median errors in km for fixed and density were 216.23 and 211.32 on Iridium and 473.08 and 467.39 on Cosmos-2251. Three pairs each. Keep the joint 2009 holdout as the event-level comparison.

## E09 seed 0, later events and risk classification

Verified all five encoder and five joint pilot jobs, including the two earlier Cosmos-1408 checkpoints. The 320 optimizer updates had zero failed pilot training arcs. No pilot forecast integrations failed. Some later supplementary forecasts did fail. Read [paired results](results/ablation-seed0/summary.csv) and [unconditional failure counts](results/ablation-seed0/coverage.csv) together. Neither learned-area method consistently improved over substituting its training median. The main paper now covers all variants.

The later event study adds 944 tracks and 414,455 states from three separate cohorts. [Verified results](results/transfer-audit/verified.csv) include both weather-independent SGP4 scores and persistence-based numerical predictions. Among 806 complete 30-day comparisons the joint model improved 702 versus fixed, 45 versus SGP4 and 261 versus the same weights with one common area. The [external control study](results/external-controls/summary.csv) preserves both SGP4 phase corrections. See TRANSFER_PROTOCOL.md for replay commands and RISK_STUDY.md for a separate risk-estimate evaluation.

## Five-seed and effective-area runs

See [replication commands and outputs](SEED_AND_ENCODER_STUDY.md). On a fresh reconstruction, first reproduce all seed-0 pilots and the fixed and density seed-1 Cosmos-1408 reference jobs with both reports as recorded in TASKS.md. The compiled sweep verifies those references. Keep all code and input fingerprints unchanged within an experiment. The sweep resumes by verified job, the grid and forecasts by object, and training by seed and epoch. The last three reporting commands use saved outputs. A changed implementation needs a new result directory.

## Adaptive SGP4 and uncertainty

Follow [the ordered reproduction commands](ROLLING_RESULTS.md). Use issuance-v2 for the cutoff-only ranking. The original issuance folder records an interrupted attempt on an unavailable forecast. Review both the predicted radii and their empirical coverage by window.

## Additional launch groups

Follow [the reproducible command sequence](CONFIRM_RESULTS.md). The two annual extractions have separate receipts. Each group stores timing, forecast-time ranks, abstentions, matched scores and independent verification checks. Run from the project root using the existing research environment.

## Calendar processing

Use the [ordered calendar commands](CALENDAR_RESULTS.md). Start with research.calendar_archives for all four years. The earlier strict extraction entry point alone cannot parse the older records without checksum digits.

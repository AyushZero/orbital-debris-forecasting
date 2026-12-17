# Five-seed replication and fragment-specific drag

## Two questions

1. How much does the original result change when initialization and training order change on the same fragments?
2. Can an encoder improve a prefix-derived effective area estimate beyond one global multiplier? We test the encoder against both a shared area and a scaled individual prior. These controls address different questions.

All position errors are Euclidean discrepancies from later catalogue states in kilometres at matched epochs. The prediction targets are fitted states. They share a representation with SGP4. They cannot establish absolute tracking accuracy or identify physical area per mass.

## Replication

The [main table](results/pilot-compiled-v1/summary.csv) gives all seeds, horizons and weather settings. The pilot uses three selected objects per available training cloud, two epochs and up to two training arcs per object per epoch. Seeds 0–4 keep the split fixed. Holding out either parent alone in 2009 is a diagnostic because the other parent shares the collision. The other three folds are the principal event comparisons. Fixed drag is deterministic. Repeating it checks reproducibility and adds no independent evidence.

The [job audit](results/pilot-compiled-v1/audit.csv) covers five folds × five seeds × four variants and 2,400 training updates. The compiled double-precision implementation keeps the reference 60 s RK4 stepping and forces. Its discrete adjoint reverses the stages using local complex-step derivatives with step 10⁻²⁴ and the real trajectory's branch decisions. PyTorch differentiates the network and updates the weights. This checks derivatives within a branch, with no claim of smoothness at shadow transitions or interpolation knots. Six [gradient comparisons](results/adjoint-validation.json) across two real arcs and three trainable variants had maximum relative norm discrepancy 1.07 × 10⁻¹³. The [22 reference replays](results/pilot-compiled-v1/parity.csv) cover every seed-0 job and two seed-1 Cosmos-1408 runs. Maximum position difference was 0.079 m or less. All passed thresholds of 100 m for positions and 10⁻⁵ for weights. Numerical agreement with the reference scheme leaves its physical approximations intact.

The [supplement](results/pilot-compiled-v1/supplement/summary.csv) uses 64 additional IDs per event, the original 30-day matched labels, persistence weather and frozen weights. The intersection requires successful forecasts for every seed and method. Read [coverage](results/pilot-compiled-v1/supplement/coverage.csv) together with [individual comparisons](results/pilot-compiled-v1/supplement/matched.csv). Standard deviations describe variation between five event medians on the same IDs. They do not measure variation across independent breakups.

## Second encoder

We chose the first 96 SHA-256-ranked IDs with valid 30-day reference forecasts per early cloud (Fengyun-1C, Iridium 33, Cosmos 2251). Ranks 1–80 per cloud enter training, ranks 81–96 enter validation. Validation measures within-cloud performance. All training and validation endpoints precede later test origins. The [selection](results/area-v2/selection.csv) fixes IDs and epochs. The three previously studied transfer events have already informed model development.

The [prefix fit](SGP4_STUDY.md) regularizes a daily energy-loss estimate towards 0.02 m²/kg at a 100 m scale. Each time-tagged record contributes relative time, preceding gap, semimajor axis change, B-star and its deviation from the fragment median, and two lagged weather fields. Context adds last semimajor axis, eccentricity and inclination cosine, log prior, predicted and observed loss, sensitivity to regularization, record count and median B-star. See [feature definitions](research/area2_data.py). Training moments standardize inputs, clipped to ±5. A 7→16→12 tanh network maps records to a masked mean. A 21→16→5 head combines it with context and returns softmax weights.

For each fit or validation fragment we propagated five candidate areas equal to the prior times ¼, ½, 1, 2 or 4, clipped to [0.002, 0.2] m²/kg. The loss is the softmax-weighted mean of log(1 + error in km) + 0.05 log²(multiplier). Three of 1,440 grid entries failed and received 20,000 km before log transformation. The [training script](research/area2_fit.py) uses 120 full-batch AdamW steps per seed, learning rate and weight decay 0.01, gradient norm cap 1 and checkpoints every ten steps. We used all final checkpoints. The inference area is the weighted geometric mean of bounded candidates followed by a geometric mean across seeds. An actual integration at this area determines each test error. Minimizing expected grid cost need not minimize error at the interpolated area.

The [validation costs](results/area-v2/fit/diagnostics.csv) range from 5.816 to 5.829 versus 6.114 for the original prior and 5.824 for the best training multiplier, 4× at the search boundary. Four seeds have lower validation cost than 4×. The margin is small. The shared area control is the training median prediction, 0.083457 m²/kg. A secondary rule added after validation shrinks both learned and 4× proposals towards the prior. For expected loss L in metres at the reference area, the rule multiplies the proposed log change by 1 / (1 + (L / 100)²). This heuristic assumes the original estimate deserves more weight when the drag signal is strong. Its weights are uncalibrated. All new proposals use the fixed atmosphere model with persistence weather. Comparison to the original encoder also changes the training sample, objective and budget.

## Late-tracking cohort

NASA lists a RESURS O1 fragmentation on 27 August 2020 in [Table 2.2](https://ntrs.nasa.gov/api/citations/20220019160/downloads/HOOSF_16e_all_for_STRIVES.pdf?attachment=true#page=61). The local archive begins in January 2021 for this analysis. The 426-day window uses 2021 and 2022 files. Membership by launch and debris name does not prove the time or cause of fragmentation for each object. Of 180 candidate IDs, 52 had earlier records within the available extracts, 26 lacked usable histories, two had short prefixes and five lacked a 30-day match. The [snapshot](results/resurs-late-426d/prepared.json) has 31,611 states in 102 tracks and 95 eligible 30-day labels. The first 14 days available per track need not capture early motion after breakup. We selected this stress test before inspecting the second encoder's scores, after earlier work on other events. It is exploratory.

## What the controls measure

The [matched table](results/area-v2/report/common.csv) uses the intersection of all ten reported methods. For each method the [coverage file](results/area-v2/report/coverage.csv) counts integration failures before matching and reports the 90th percentile and maximum on that intersection. The [pairwise table](results/area-v2/report/contrasts.csv) uses all available pairs in each separate comparison. Missing forecasts never count as wins. Resampling the same IDs for both methods preserves pairing. The interval describes differences of medians. The median of individual changes is a distinct statistic. Resampling fragments cannot represent uncertainty across new events. The large CZ-6A sample would dominate pooled scores, so event medians are shown separately.

For a direct test of assigning corrections, the [validation control](results/area-v2/report/specificity.csv) holds each object's five costs and individual prior fixed. It reassigns the five-dimensional probability vector from another member of the same cloud or from the object itself. For cost matrix C and weight matrix W, the diagonal mean of C Wᵀ is the assigned cost. The mean of every entry is the exact expectation over uniform permutations. The central range comes from 5,000 permutations per cloud using seed 42. This post hoc check uses the expected grid cost on 16 validation fragments per cloud. It does not estimate the position error of a newly propagated trajectory.

The [time-step study](results/area-v2/steps/scores.csv) selected the first eight IDs by SHA-256 per later event, independent of the sign of the error. It held the initial state, weather, area, propagation endpoints and label fixed. Across 48 trajectories, the median endpoint separation between 60 and 15 s steps was 28.0 m and the largest was 1,345 m. All 24 paired rankings persisted. The maximum 30 versus 15 s separation was still 904 m. The finer step is a sensitivity reference with its own discretization error. The small NOAA-17 median gap motivated the [full NOAA-17 follow-up](results/area-v2/noaa-steps/complete.json).

For all 106 NOAA-17 pairs, the V2 minus scalar difference of medians was +87.5 m, +93.3 m and +87.5 m using 60, 30 and 15 s steps, respectively. V2 won five times at each resolution. No paired ranking flipped between the coarsest and finest steps. The relative result was stable in this experiment despite larger absolute trajectory shifts on some fragments.

## Reproduce in PowerShell

Start from the authorized and prepared data, reference pilot, earlier event scores and saved early-cloud baselines described in [execution notes](EXECUTION_NOTES.md). Keep the original reference tag separate. Stop at the first failure and rerun that command using its existing checkpoints. Run from the project root with assertions enabled.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -m research.validate_adjoint
python -m research.seed_sweep
python -m research.seed_report 2
python -m research.area2_data
python -m research.area2_rollout grid 3
python -m research.area2_fit
python -m research.area2_rollout evaluation 3
python -m research.area2_guard 2
python -m research.area2_steps
python -m research.area2_noaa 3
python -m research.area2_holdout prepare
python -m research.area2_holdout score
python -m research.area2_report
python -m research.area2_specificity
python -m research.area2_plot
python -m research.area2_paper
python -m pytest -q tests
python -m research.verify_area2
~~~


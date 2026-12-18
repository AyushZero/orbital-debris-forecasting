# Physics-Informed Neural ODE Modeling Of Satellite Collision Debris

**[Project review (PDF)](PROJECT_REPORT.pdf) · [Read on GitHub](PROJECT_REPORT.md)**

We train fragment-specific neural corrections through an orbital propagator. The [chronological comparison](S13_RESULTS.md) reduced the 30-day median catalogue discrepancy from 228.64 to 176.77 km on 105 previously studied fragments. The interval included zero. [Robustness experiments](S14_RESULTS.md) identified limited low-altitude training coverage. The H-series calibration study is paused.

**Start with the [teammate guide](GETTING_STARTED.md)** to inspect saved results, run the tests without downloads or reproduce experiments in a separate directory. See the [architecture](ARCHITECTURE.md), [diagram](architecture.svg), [research protocol](RESEARCH_PROTOCOL.md) and [checkpoint log](TASKS.md). The [H26 protocol](H26_PROTOCOL.md) and historical diagnostic are complete.

Catalogue attribution applies throughout this repository, including the test fixtures, plots and tables. Satellite catalogue and orbital element data courtesy of U.S. Space Command (USSPACECOM), via [Space-Track.org](https://www.space-track.org/documentation). The analysis and conclusions are our own.

## New experiments

- [Robustness to unreliable initialization](S14_RESULTS.md) compares conservative fallback, withheld fits and perturbed training on the chronological development split. See the [protocol](S14_PROTOCOL.md).

- [Chronological neural model transfer](S13_RESULTS.md) compares short and longer training on Fengyun with forecasts of the 2009 collision. See the [protocol](S13_PROTOCOL.md).

- [Training a fragment encoder through the propagator](S12_RESULTS.md) reports six trained networks, state and area ablations and internal validation. See the [protocol](S12_PROTOCOL.md).

- [Sensitivity to the final observation](S11_RESULTS.md) tests earlier state predictions and conditional replacement against synthetic errors and catalogue histories. See the [protocol](S11_PROTOCOL.md).

- [State and drag estimation](S10_RESULTS.md) compares single and coupled corrections on withheld training tails and synthetic controls. [S10 protocol](S10_PROTOCOL.md).

- [Low-altitude drag and short-arc fitting](S09_RESULTS.md) reports the [density audit](S09_PROTOCOL.md) and [validation on 128 fresh fragments](S09B_PROTOCOL.md). Neither panel supported replacing the full-prefix fit.

- [Individual versus shared drag corrections](S08_RESULTS.md) evaluates chronological forecasts, sampling bias and an independent low-altitude breakup. See [development](S08_PROTOCOL.md), [replication](S08B_PROTOCOL.md) and [sensitivity](S08_SUPPLEMENT.md) protocols.

- [Coupled state and drag estimation](S07_RESULTS.md) tests the model on additional fragments and a separate 2024 breakup. See [development](S07_PROTOCOL.md) and [validation](S07B_PROTOCOL.md) protocols.

- [Release timing and tracking sensitivity](S05_RESULTS.md) and [closest-approach tests](S06_RESULTS.md) report controlled synthetic experiments.

- [Initial-state and transfer results](S04G_RESULTS.md) compare eight numerical variants on 144 additional objects. The state update failed its [advance criterion](S04G_PROTOCOL.md).

- [First-review orbit results](S04_RESULTS.md) compare our fragment-specific drag selector, neural ODE, fixed physics and SGP4 on 72 held-out fragments. See [the frozen comparison](S04_PROTOCOL.md).

- [Our orbit model and fragment simulator](SIMULATOR.md) compares five seeds on 135 catalogue targets and tests velocity and drag recovery after a synthetic release. Run the simulator without downloading archives.
- [H26 fixed-time sensitivity](H26_RESULTS.md) closes the historical calibration branch. H24 remains the reference.

- [H20 unused launches](H20_RESULTS.md) tests the H19 lower bound and solar adjustments on eight additional launch groups.
- [H21 solar protection](H21_RESULTS.md) tests the 95% radius floor outside the day-260 period and documents late failures.
- [H22 orbital history](H22_RESULTS.md) investigates days 122 and 317 and compares direct radius models using B-star revisions, observation age and historical propagation errors.
- [H23 launch transfer](H23_RESULTS.md) tests 45 held-out launches and measures how smaller uncertainty radii affect coverage and loss.
- [H24 eccentric orbits and statistical checks](H24_RESULTS.md) investigates the Meteor 8 misses and compares calibrated models across two historical test years.
- [H25 radius budgets](H25_RESULTS.md) tests uncertainty reduction across three years and examines missing targets for Centaur 14 and AMC 14.

- [H19 coverage reliability](H19_RESULTS.md) evaluates chronological recalibration and a forecast-time lower bound for the H18 blend.

- [H18 quantile models](H18_RESULTS.md) compares the direct learner and blend with fixed inflation on four schedules.
- [G01–G02 matched encoders and E06 calibration](G_RESULTS.md) reports held-out fragment forecasts and a three-satellite scale check.
- [E10 review](E10_REVIEW.md) records source checks and the isolated installation results.

- [H17 day 260 analysis](H17_RESULTS.md) evaluates three shifted schedules, records two model limitations and prepares a later-year comparison.

- [H16 shared uncertainty correction](H16_RESULTS.md) examines the May 2025 coverage drop and evaluates nine additional groups on shifted forecast dates.

- [H15 feedback validation](H15_RESULTS.md) tests two adaptive uncertainty adjustments on ten unused launch groups and identifies the windows where coverage remains low.

- [H14 B-star residual learning](H14_RESULTS.md) evaluates a learned uncertainty scale on eight fresh launch groups and documents where the 90% coverage target still fails.

- [H13 geometry and calibration](H13_RESULTS.md) compares eccentricity, perigee and both coordinates on seven additional launch groups.

- [H12 validation on unused debris groups](H12_RESULTS.md) tests 2024 calibration against 2025 forecasts for SL-14, Centaur and AMC-14. It includes per-window outcomes and an independent replay of the raw SGP4 scores.

- [Calendar transfer, 2018–19 and 2024–25](CALENDAR_RESULTS.md) includes [verified archive results](results/calendar-v1/verification.csv), [position comparisons](results/calendar-v1/positions.csv) and [Fregat coverage diagnostics](results/calendar-v1/fregat-audit/diagnostics.csv).

- [H06–H08 transfer and B-star combinations](CONFIRM_RESULTS.md) reports 8,160 additional forecasts, the held-back DMSP comparison and [window-level diagnostics](results/confirm-v1/windows.csv).

- [Adaptive SGP4 and uncertainty](ROLLING_RESULTS.md) covers nine later CZ-6A windows, with [forecast errors](results/adaptive-sgp4-v1/metrics.csv), [error radii](results/adaptive-sgp4-v1/intervals.csv) and [review rankings](results/adaptive-sgp4-v1/issuance-v2/summary.csv).

- [Five seeds and the second fragment encoder](SEED_AND_ENCODER_STUDY.md) documents the 100-job replication, the 135 matched follow-up forecasts, the learned correction to the energy prior and the late Resurs O1 cohort. The full sweep lives in [pilot-compiled-v1](results/pilot-compiled-v1/summary.csv). The earlier pilot folder is the reference implementation.

- [Three later events](TRANSFER_PROTOCOL.md) with [verified errors](results/transfer-audit/verified.csv) and a [comparison plot](results/transfer-audit/comparison.pdf).
- [Held-out area encoder and combined forecasts](results/ablation-seed0/summary.csv) for the original three events. The paper separates the pilot sample from additional objects.
- [ESA high-risk message study](RISK_STUDY.md) with its own mission-separated evaluation. It uses a different dataset and outcome.

## SGP4 and ML demonstration

[Study and mathematics](SGP4_STUDY.md) · [Comparison figure](results/sgp4-hybrid-v1/comparison.pdf) · [Fragment-specific area estimates and errors](results/sgp4-hybrid-v1/area-summary.csv)

From this workspace in PowerShell, run a historical demonstration with no retraining.

~~~powershell
$env:PYTHONPATH = ".deps"
python -m research.forecast_demo 51512
~~~

The command prints positions from the latest prefix SGP4 and the day-90 local correction model. It saves [the result](results/sgp4-hybrid-v1/demo/51512-30.0-90.json). A position shift measures disagreement. Later observations are needed to score accuracy. The demonstration uses existing local models and historical inputs only.

## Local check

PowerShell in the project root, using this machine's Python 3.11 and local orbit libraries:

```powershell
$env:PYTHONPATH = ".deps"
python -m pytest -q tests
```

On a fresh machine use Python 3.11 and a virtual environment instead. Do not copy .deps across machines.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe -m pytest -q tests
```

In the following commands use the same interpreter. This implementation uses CPU float64, one trajectory at a time. Time one object before scaling. The actual forecasts and training are delegated to the execution phase.

## Inputs

- Obtain the [ESA archive](https://zenodo.org/records/4463683) separately. Run `python -m debris.esa data/raw/esa_train.csv` on the extracted labelled training CSV. This prints the header and writes results/esa.csv. Inspect excluded rows and units. The latest nonnegative time to closest approach per event is used. The calculation treats spans as diameters and both RTN frames as aligned. Verify those assumptions before comparing methods. ESA is optional for orbit preparation.
- Save the [GFZ daily file](https://kp.gfz.de/fileadmin/files_for_gfz_cms/Kp_ap_Ap_SN_F107_since_1932.txt) as data/raw/gfz.txt. Include at least 81 prior days and all dates through the final target. Retain the original comments. Missing definitive days raise an error at use. Cite GFZ and [Matzka et al.](https://doi.org/10.1029/2020SW002641).
- Build data/raw/members.csv with exactly the columns `NORAD_CAT_ID,cloud`. Use approved [Space-Track](https://www.space-track.org/documentation) historical SATCAT records, check names, launch IDs and event attribution, include decayed debris, and keep a separate audit of ambiguous membership. Allowed labels are fengyun (2007-01-11), iridium and cosmos2251 (2009-02-10), cosmos1408 (2021-11-15). Supply all four. Never guess membership from launch alone.
- Cache authorised GP history CSV exports as data/raw/gp001.csv, gp002.csv, etc. Keep full source columns. Required fields are NORAD_CAT_ID, OBJECT_TYPE, OBJECT_ID, EPOCH, CLASSIFICATION_TYPE, EPHEMERIS_TYPE, ELEMENT_SET_NO, REV_AT_EPOCH, ARG_OF_PERICENTER, BSTAR, ECCENTRICITY, INCLINATION, MEAN_ANOMALY, MEAN_MOTION, MEAN_MOTION_DOT, MEAN_MOTION_DDOT and RA_OF_ASC_NODE. Include DECAY_DATE when available. Use ISO UTC and ordinary decimal numbers. Check source access and reuse rules before retrieval. Do not commit data or credentials. No automated account access.
- Save checksums, query intervals, retrieval dates and source terms in data/raw/provenance.md. Keep immutable exports. Stage history only for the planner's first 14 months. The importer applies a 426-day cap.

## Prepare and inspect

```powershell
python -m debris.prepare
python -m debris.audit
```

The importer stages deduplication in SQLite, keeps the first row for a repeated ID and epoch in sorted file order and writes per-object NumPy arrays in data/clean. Columns are UTC Unix seconds, GCRS x/y/z in m, vx/vy/vz in m/s and BSTAR. The last is a prefix feature only. Check counts.json, index.json and audit.json. If interrupted rerun preparation from cached files before starting models. Do not prepare while training.

## Pilot commands for the execution agent

```powershell
python -m debris.run --tag pilot --model fixed --fast --weather persistence observed
python -m debris.run --tag pilot --model density --fast --weather persistence observed
python -m debris.report results/pilot/cosmos1408/seed0
python -m debris.run --tag pilot --model encoder --fast --weather persistence observed
python -m debris.run --tag pilot --model joint --fast --weather persistence observed
python -m debris.report results/pilot/cosmos1408/seed0
```

Start with the first two models only. The pilot takes three IDs per cloud in stable hash order, independent of outcomes. A sparse pilot may yield no pairs. Record that result. For a larger predeclared cohort use a new tag and the same limit for every variant. Never select IDs by future success.

Each model writes a manifest, training logs, checkpoint.pt for learned variants, per-object predictions and complete.json. Rerun exactly the interrupted command to resume. Only load local trusted checkpoints. Keep the same environment. A changed code, input or settings hash requires a new tag. Avoid simultaneous writers for the same run. A failed trajectory is recorded as a failure. Missing weather or an unexpected schema stops the run. Fix the cause and keep the failed run for diagnosis.

## Protocol and scale

- Default seed 0, Cosmos-1408 held out, 60 s RK4, 0.02 m²/kg reference, Cd 2.2, Cr 1.3, two epochs and up to two consecutive pairs per training fragment per epoch. Training starts at the prefix endpoint. Gaps of 10 min to 12 h qualify first, then up to 24 h. Each arc starts from a catalogue state. These are observed restarts, with no optimized intermediate states or continuity penalties. The loss is log(1 + squared position error in km) plus 0.01 times each squared log offset. No held-out early stopping.
- Prefix requires three measurements spanning at least seven days in the first 14 days. Its last measurement is the forecast origin. The encoder sees elapsed time, semimajor axis, its change and transformed BSTAR. Only labels within ±1 day of each requested horizon count. Integration stops outside 120–2100 km. This is a domain limit, not a confirmed reentry.
- Use `--weather persistence observed` on every variant for both scenarios and append `observed` to the report command for the diagnostic. Use `--fold both2009` for the joint event holdout. Use distinct tags for ablations such as `--disable srp moon sun` or step refinement with `--step 30`. See `python -m debris.run --help`.
- Before using `--limit 0` (all objects), profile memory and speed, check step convergence and validate atmosphere approximations. A 180-day arc at 60 seconds uses 259,200 steps. The reference code prioritizes inspectability. Batching or compilation is advisable before scaling. The per-seed pilot gate is descriptive. Report every fold, seed and missing case before drawing conclusions.
- No automated future work is scheduled. Continue from TASKS.md and record each command there.

## Combining seeds

For a given fold, run each variant with identical settings across seeds 0 through 4. After all complete, use `python -m debris.aggregate results/pilot/cosmos1408` and, for two-scenario runs, `python -m debris.aggregate results/pilot/cosmos1408 observed`. These write per-horizon means and sample standard deviations of per-seed statistics. Missing pairs suppress the corresponding aggregate. Check the counts before comparing groups. These summaries do not measure predictive interval coverage.

## Space-Track bulk import

Follow [Space-Track signup and export](SPACE_TRACK.md) for the browser downloads and single import command. [Execution notes](EXECUTION_NOTES.md) record current numerical evidence. Prepared weather logs short causal fills in weather-fills.json.

## Executed pilot configuration

The current pilot used the optional Numba CPU backend for forward evaluation and the PyTorch integrator for training. Run the same settings for every variant in this tag.

```powershell
$env:PYTHONPATH = ".deps"
python -m debris.run --tag pilot --model fixed --fast --weather persistence observed
python -m debris.run --tag pilot --model density --fast --weather persistence observed
python -m debris.report results/pilot/cosmos1408/seed0
python -m debris.report results/pilot/cosmos1408/seed0 observed
```

Numba 0.64.0 was used locally. Omit the optional flag on a machine without Numba and use a fresh tag for its results. The completed bulk preparation used `python -m debris.prepare --frame-grid` followed by `python -m debris.audit` and `python -m debris.import_report`. The default direct frame transform remains available. The exact results and comparisons are in [execution notes](EXECUTION_NOTES.md).

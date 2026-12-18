# Physics-informed forecasting of satellite debris

Ayush Singh and Sarvadnya Kulkarni | BTech major project | S25 guide review

## What the project delivers

We built a numerical orbital propagator and trained neural networks to correct the initial state and effective area of individual fragments. Two additional experiments reconstruct a simulated breakup and estimate contact frequency for prescribed encounter conditions.

**Which method should we use?** Keep the coupled physical fit as the default. The neural model improved the typical forecast on the development collision. On additional fragments from a later event, its median discrepancy was more than twice the physical baseline.

### Median 30-day position discrepancy in km

| Method | 2009 development | 2024 transfer |
|---|---:|---:|
| Matched fragments | 105 | 91 |
| Coupled physical fit | 228.64 | 1,087.67 |
| Neural correction | 176.77 | 2,266.26 |
| Physical selector | 144.69 | 1,025.34 |

The neural row uses the S13 short joint ensemble in development and its guarded version in transfer. Both versions gave the same development median. The guard preserves the raw forecast on an unusable physical fit. The selector chooses between two drag models using only historical observations.

**What the numbers mean.** We measure 3D distance from a later catalogue fit. That fit has its own errors. The 2009 objects came from one collision and were reused during development. The 2024 evaluation reserved new fragment IDs from a previously studied event. Generalization to an unseen event remains open.

### Evidence for the review

The project includes trained parameters, repeatable examples, per-fragment research records and comparisons that retain failed forecasts. The three programs can be demonstrated separately without the original catalogue archive. None is validated for operational flight decisions.

## How the forecasting model works

**Build a history.** Start with up to 14 days of two-line orbital elements. Convert each record to a state at its own epoch and transform into a common inertial frame. After the cutoff our own integrator propagates freely using completed-day weather persistence.

**Fit the physics.** Reverse integration links past along-track residuals to initial phase, semilatus rectum and effective area per mass. Bounded least squares regularizes these three corrections. The force model includes Earth gravity with J2, Sun and Moon gravity, solar radiation pressure and atmospheric drag. Area can absorb errors in density or initial conditions.

**Train the encoder.** A permutation-invariant network reads time-tagged observations and fit information. Sensitivities through the 60-second numerical solver let it learn from later position errors. For S13 we trained 12 networks from random initialization, covering two schedules, three correction choices and two seeds. Six epochs per run produced 72 saved epoch checkpoints.

### How much did each step add?

| Development method | Day 1 | Day 3 | Day 7 | Day 30 |
|---|---:|---:|---:|---:|
| Matched fragments | 84 | 98 | 91 | 105 |
| Fixed area | 5.88 | 17.33 | 51.58 | 450.34 |
| Physical fit | 4.50 | 9.79 | 24.86 | 228.64 |
| Short joint encoder | 4.09 | 8.62 | 23.68 | 176.77 |

Values are medians in km. Forty-one Fengyun histories set normalization. Only 35 fragments contributed the 61 day-one and day-three labels for the short schedule. The 2009 collision supplied no gradients for this chronological refit.

The day-30 neural difference was −51.87 km with a paired 97.5% interval of [−122.03, +19.17]. The apparent 22.7% gain remains uncertain. The day-three mean worsened from 53.28 to 69.65 km. This motivated the fallback guard.

### How we checked reliability

We compared forecasts on the same matched objects and resampled fragments together across methods. The intervals reflect sampling within the observed events. A forecast that exited the model domain received a 20,000 km penalty. At day 30 both physical and neural forecasts incurred one penalty and four further errors above 10,000 km.

A separate physical selector used an earlier part of each history to test whether a wider drag estimate helped. It achieved the lowest development median. We froze that decision rule and the trained network before scoring additional fragments.

## What failed and what changed

**Transfer test.** We locked 96 additional CZ-6A fragments before matching targets. Of these, 82 matched at day seven and 91 at day 30. No missing target was replaced. On the primary 30-day comparison the selector improved 22, tied 39 and worsened 30 forecasts.

The selector changed the median by −62.33 km with a paired 95% interval of [−334.07, +9.81]. Mean discrepancy rose by 60.66 km. One fragment, 60698, worsened by 5,525 km after all three fitted corrections reached their limits. Its historical check had favored the wider fit.

**Why large errors persist.** Four completed extreme S13 forecasts lagged by 96 to 103 degrees in orbital phase. Halving the time step did not change the classifications. Changes to training coverage, feature scaling and gradient clipping also failed the advancement criteria.

### A literature-inspired test on development data

We tested observation age and outlier weighting after reviewing Levit and Marshall, section 5.1. All 295 control forecasts reproduced. The same 105 collision objects were used for two related comparisons. The 85 other histories came from Fengyun.

| Discrepancy in km | Coupled | Both weights |
|---|---:|---:|
| Fengyun short median | 12.02 | 12.92 |
| Collision short median | 8.66 | 7.27 |
| Collision day 30, median | 228.64 | 228.64 |
| Collision day 30, 90th percentile | 3,288.21 | 3,447.33 |

The primary median change was 0.00 km [−25.48, +34.20]. We retained the original fit. The program now reports active parameter limits. In a follow-up check, the 38 fits with no active limit had a 30-day median of 30.53 km. The 27 with all three active had 961.53 km. This exploratory association needs independent testing.

### What happened to the neural correction?

On the 91 transfer matches, the guarded encoder raised the median by 1,178.60 km. Its secondary paired 95% interval was [+616.32, +1,990.67] km, without adjustment for multiple comparisons. Eight neural predictions exceeded 10,000 km against five physical forecasts. We kept the trained encoder available for comparison and chose the physical fit for routine experiments.

## What can be demonstrated

**Propagation.** Twelve artificial orbital records exercise both the physical fit and the trained encoder. In 64 paired simulations, day-to-day density correlation raised the along-track standard deviation at day 30 from 10.70 to 17.65 km. This illustrates sensitivity to an assumption. The example hits the lower area limit and has no independent truth data.

**Breakup.** The example recovered a release at 44.926 s against an injected 45 s. Initializing the impulse from the observations removed 11 late independent fit failures. A common epoch did not reliably improve the 24-hour forecast. Refinement improved eight of nine contaminated tracks and worsened one. None of 5,896 archived fragments had three retained epochs in the first 30 hours from the start of its event date.

**Encounter.** For a synthetic 1 m miss at 103.25 s, 6,019 of 65,536 sampled paths reached the combined 0.5 m radius. The contact estimate was 9.18% under the imposed uncertainty. In a separate boundary case the plane approximation gave 39.34% against 29.53% within the window. Use the window simulation when boundary warnings appear.

### Run from the project root after installing requirements-research.txt

~~~text
python -m research.propagation examples/orbit.json --sensitivity 64
python -m research.breakup examples/release_observations.json --refine-outliers
python -m research.encounter examples/encounter.json
~~~

**Evidence still needed.** An untouched event and independent orbit references would test forecast transfer. Early tracking and parent states are needed for breakup validation. Encounter work needs realistic joint covariances and calibration. The three demonstrations have different input assumptions.

### Research record

GETTING_STARTED.md covers setup. S13, S19 and S20–S24 results document the experiments. S25_REVIEW.md contains the final comparison, literature links and diagnostics. Key sources include Levit and Marshall (arXiv 1002.2277), Paul et al. (arXiv 2210.16992) and NASA NTRS 20190028900.

Satellite catalogue and orbital element data courtesy of U.S. Space Command (USSPACECOM), via Space-Track.org. Weather indices from GFZ, Matzka et al. (2021), DOI 10.1029/2020SW002641. The analysis and conclusions are our own.

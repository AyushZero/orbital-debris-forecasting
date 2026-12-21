# TLE-native Neural ODE study

The project title stays unchanged. This experiment separates compatibility with the input data from improvements in prediction.

## What is established and what we developed

The analytical control reimplements near-Earth WGS72 equations from [Vallado et al., Revisiting Spacetrack Report 3](https://celestrak.org/publications/AIAA/2006-6753/). It is mathematically an SGP4 implementation. Credit for those equations belongs to the original authors. It runs without calling an external SGP4 library, as does the neural predictor. This implementation covers the project's near-Earth domain, excluding periods of 225 minutes or longer. The published valid-state comparison covers nine cases and 158 position and velocity samples. It does not certify malformed inputs, the full error table or deep-space orbits.

Earlier models used the printed TLE mean-motion derivative as a driving rate. [CelesTrak's TLE reference](https://celestrak.org/columns/v04n03/) explains why that differs from SGP4. The new control recovers mean motion, uses B* with the low-perigee atmospheric branches and integrates analytical drift before reconstructing periodic position and velocity. The independent library comparison agreed to within 0.000001 km in position error across 7,477 development and evaluation rows, including six matching failure classifications. This is a numerical compatibility test only.

Our experimental component learns a continuous perturbation of mean motion and longitude, bounded by a drag response dependent on estimated altitude change. It also modifies the mean orbital plane and eccentricity. It uses past prediction errors from up to eight historical intervals and completed weather bins. The controls are independent of requested horizon and the rate changes enter before periodic reconstruction. The loss combines TEME position, velocity and nonsingular element features with a penalty for degrading the analytical forecast. The analytical limit is recovered by zeroing neural controls. The resulting model is derived from SGP4 theory and should be described that way. Novelty and operational readiness remain unestablished.

## Methods reviewed and compared

- [ESA dSGP4](https://esa.github.io/dSGP4/) demonstrates differentiable propagation and hybrid learning. We ran the published example weights already archived in prop-v1. They were not retrained for our population. Inputs and times match, but the example uses its own constants and normalization.
- [Orekit DSST](https://test.orekit.org/site-orekit-development/apidocs/org/orekit/propagation/semianalytical/dsst/DSSTHarvester.html) separates mean and short-period effects. We borrowed the separation, without claiming DSST performance. An optional averaged J5-J8, solar, lunar and shadowed radiation-pressure experiment had small, mixed effects. It uses a fixed area-to-mass assumption. Keep it outside the primary forecast.
- [SGP4-XP evaluation](https://ai-solutions.com/wp-content/uploads/2023/01/1.AMOS_2022_SGP4XP.pdf) motivates sensitivity to fit length and independent range validation. We did not run XP. Test fit spans with development launches before importing a different orbit model.
- [Data-driven satellite drag modeling](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2025SW004729) highlights irregular observations and catalogue limitations. Our history features measure past model errors using the actual time gaps. Matched retraining without the eight error features improved the five-fold medians but hurt the combined model's medians. The features are not uniformly beneficial.
- A separate histogram gradient boosting baseline learned normalized phase residuals with the same training objects. On the 540 combined comparisons it had lower mean error at every horizon, while the Neural ODE had lower medians than the tree. Test robust tail objectives on development groups.

## Reading the results

All panels were examined in prior development. The five folds exclude each named event from that fit. The combined fit trains on 6,486 forecasts, excludes 451 validation cases and is evaluated separately on 211 extra and 329 archive forecasts. Do not conflate the cross-validation ensemble and the combined deployed weights. All splits are retrospective. The two 2009 collision parents are one event. A launch group need not be a collision. Position references come from later TLEs evaluated at their own epochs. Missing tracking limits coverage. Failed predictions receive 20,000 km. The independent range replay comprises 645 CHAMP and 174 ANDE-C samples, with repeated spacecraft and approximate station positions. Range errors are different from position errors.

See results/native-v1/summary.csv. Lower errors are better. The five-fold three-day median improved in all five groups. The combined model improved three- and seven-day medians but lost at one day. Earlier unified-v1 scored better on the five-fold seven-day median. Do not replace all earlier models on this result.

## Local replay

From the project root with PYTHONPATH=.deps and OMP_NUM_THREADS=1, run python -m research.native_ode results/prop-v1/example.json --days 1 3 7. This accepts one object's chronological TLE pairs spanning 7-14 days with initial mean perigee 155 to below 300 km. Requires local Kyoto, GFZ and density files. Output is approximate TEME km and km/s. The example is historical. For new years the local weather archive must cover the origin.

For the original experiment, run python -m research.native_verify, then native_history, native_train, native_score, native_laser, native_alternatives, native_ablation and native_summary under research. Local raw, adaptive, laser and ESA archives required. Training reuses existing fold weight files. Use a fresh output folder for changed inputs or methods. The first run used seeds 17, 29 and 41 and 32 epochs per fit. Replaying the scoring scripts regenerates tables. The receipt is a post-run checksum manifest.

## Atmospheric calibration and transfer follow-up

The transfer model integrates a drag rate based on the catalogue mean-motion derivative or the analytical B* rate. It uses recent orbital history to correct the starting motion. The new calibration estimates the density scale height from NRLMSIS 2.0 at perigee and 20 km above it, averaged over four longitudes. It uses the previous completed day's solar flux and Ap, plus a trailing 81-day flux average. It holds that profile fixed throughout each forecast. This approximation omits future storm changes. It is distinct from SGP4-XP.

For each fold, 48 settings vary the scale-height mixture, a bounded blend of the two drag estimates and the initial motion adjustment. Selection uses only validation data, averaging log(1 + error) across the median, mean, 90th and 97th percentiles at each horizon. Each fold has its own fitted weights and calibration. The combined model is evaluated on the separate 540 forecasts.

[Aggregate errors and failure counts](examples/native_msis_summary.csv) include the original neural model, unified, transfer and calibrated predictors. In the five historical folds, the calibrated model reduces seven-day median error from 1,721.89 to 1,613.83 km. The earlier transfer version retains better one- and three-day pooled medians. On the combined panel the calibrated three-day median is 102.35 km versus 100.75 for SGP4. Its one-day 90th percentile falls from 272.6 to 192.3 km. No universal model switch follows from these comparisons.

For the December 2009 CHAMP laser comparison, median absolute range errors at 1/3/7 days are 0.730/1.417/4.626 km against SGP4 at 0.747/1.840/4.160 km on 13/16/11 samples. November observations were outside the study's perigee range. These checks cannot establish performance on unseen collision fragments.

### Reproduction

With the historical archives and earlier experiment outputs present, run these commands from the repository root.

~~~powershell
$env:PYTHONPATH=".deps"
$env:OMP_NUM_THREADS="1"
python -m research.native_transfer_train
python -m research.native_msis
python -c "from research.native_transfer_range import main; main(calibrate=True)"
~~~

For inference only, copy examples/native_transfer_combined.json to results/native-transfer-v1/combined.json and examples/native_msis_settings.json to results/native-msis-v1/settings.json. Keep local GFZ, Kyoto and Delft drivers available as above. Call research.native_msis.forecast(pairs, [1,3,7]). Raw tracking histories and external data products are excluded from Git. The optional Zenodo reentry inventory requires h5py.

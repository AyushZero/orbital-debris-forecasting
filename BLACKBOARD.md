# Research blackboard

Current project title: **Physics-Informed Neural ODE Modeling of Satellite Collision Debris**
Parked alternative only: **Physics-Informed Modeling and Prediction of Space Debris Dynamics**

## Decision rules
- One primary independent orbital predictor. Keep SGP4, the hybrid and simpler physics as benchmarks. Document dependencies at training, prediction and evaluation separately.
- Old panels are development evidence. Keep new event families sealed across all stages, including feature normalization and model selection. A new fragment from a known breakup is not a fresh event.
- Compare the same epochs. Report failure counts, typical and tail error, per-event wins, measurement source and tracking loss. Don't tune on the final panel.
- Borrowed from debris-project-notes-full.md: isolate each force and learning component, compare a fixed drag control, run multiple seeds and prioritize held-out breakups.

## Active
- Raw TLE mean elements into a separate phase ODE. Test eccentricity-dependent decay, history thinning, multiple windows and event weighting on archived events. Catalogue references only.

## Queue
- Compare slow and fast drag responses with a state-space filter for noisy element histories. Use innovations to detect a regime change without future observations.
- Test co-rotating air and latitude-dependent density, eclipse-gated solar radiation pressure and non-zonal gravity separately. Avoid counting a force twice when a drag estimate already absorbs it.
- Compare direct acceleration integration with the phase model and a small sequence encoder. Calibrate perturbations on measured tracking noise before simulating extra trajectories.
- Seek independent tracking of identified fragments including epochs, stations, uncertainty and frames. Keep ANDE range and debris position metrics separate.

## Findings from raw-v1
- Below 300 km the validation winner used multiple windows in four folds. One fold picked thinning. Equal-event average log(1 + km) was 5.603 for SGP4, 5.617 for single windows, 5.635 for repeated windows, 5.630 for weighting, 5.626 with thinning. Repeating observations can increase the influence of well-tracked objects. Next compare weighting per object and launch together with validation by whole event.
- The eccentricity-dependent drag heuristic helped Breeze-M and USA 193 and hurt some near-circular populations. Replace the 50 km heuristic with a trajectory integral of relative density around the orbit and compare at fixed initial drag. Keep a version with zero neural adjustment as control.
- Exploratory first-order J2/J3 mapping from mean to instantaneous position reduced the one-day median by 3.70 km. The three-day median beat SGP4 on four of five groups, yet only 591/1179 individual predictions won. Investigate the one-day collision tail first, then longer-term phase drift. Require new event data to confirm any gain.
- The independent raw prototype is a deliberately small comparison, separate from the existing numerical and hybrid paths. Next combine the effective pieces with the numerical solver only after verifying the mean-to-instantaneous conversion. Test whether atmospheric forcing helps without supplying any SGP4 states.

## Unified-v1 results and new questions
- One model with shared physical and learned trajectory. Preserve older numerical and hybrid controls separately. Physics-only and neural comparisons in results/unified-v1/summary.csv. The neural part lowered all three pooled medians on the five original groups but hurt some individual populations. Cosmos 2421 lost at all three medians. The second panel lost both individual one-day medians even though its pooled median improved. Always report per-group comparisons.
- Test robust initial drag and history consistency on fast decayers. Compare estimated drag rate to effective area from independent tracking. Refresh averaged external forces along the orbit and isolate sensitivity to the assumed SRP area. Check step convergence during rapid decay. Do not substitute a predicted position for survival after reentry.
- Seek new orbital histories outside the used annual archives, with breakup identity checked separately. Space weather is not new fragment tracking. Keep the next event sealed.

## Coupled-v1
- Keep unified-v1 available. Refreshing the orbit-averaged forces alone is competitive. Radial and normal neural harmonics made little difference to the pooled three-day median. Check their scale against measured uncertainty before adding more capacity.
- Cosmos 2421 shows a failure in the initial drag multiplier at three days. Test shrinkage toward observed mean-motion slopes using development groups only. Check whether a model of quiet solar conditions needs independent calibration.
- CHAMP confirms some range gains, yet shares satellite identity across days. A dedicated fragment-tracking dataset remains a higher priority than more single-satellite passes.
- Direct Cartesian solver needs improved initial velocity reconstruction and density normalization before committing to expensive end-to-end fits. Try a multiple-shooting fit across historical mean elements only.

## Adaptive-v1
- Expanded training and gates improved validation at one and three days. Fresh-launch medians still lost at all horizons despite lower mean errors. The 2020 subset won at one and seven days but is only part of the test. Break out eccentricity, area proxy, tracking cadence and solar regime on development folds before drawing conclusions. Compare each change with a matched retrain on identical data.
- The history velocity adjustment improved direct Cartesian validation. End-to-end finite differences for a small control head are feasible. Do not scale up until the spread over seeds and across development groups justifies the cost. Separate velocity and drag sensitivities by including multiple target times for the same origin.
- Reserve verified breakup IDs with timestamps and independent sensor measurements next. Annual local TLE coverage now spans 2005-2025.

## Native-v1
- Keep the analytical control for compatibility testing and ablate new terms against it. The control is a near-Earth SGP4 reimplementation. The learned continuous dynamics and their evaluation are the project contribution under test.
- Gradient boosting has lower combined mean errors at all horizons. Try a heavy-tailed loss and quantify whether the same few forecasts dominate each model. Historical error inputs helped combined medians and hurt fold medians. Compare short and long observation windows without tuning on these panels.
- Preserve the earlier unified model as a strong seven-day comparator. Demand independent tracking, especially on fast decayers, and avoid claiming a universal winner from these retrospective results.

## Native transfer
- The earlier unified solver uses the TLE half derivative of mean motion and nonlinear height feedback. In native_transfer the learned scale height spans 40–70 km. Weight recent estimated drag more when it differs from the long history. Estimate initial motion from the discrepancy. Keep the periodic and gravitational conventions. Replace secular decay and phase with integrated rates. B* variant changes the primary forcing while retaining derivative inputs. Fixed removes the extra adaptive features and initial offset branch together. These comparisons do not isolate a single causal parameter.
- Study https://ai-solutions.com/wp-content/uploads/2023/01/1.AMOS_2022_SGP4XP.pdf for XP type 4, J5, solar radiation pressure and Jacchia-70. Our catalogue has ordinary TLEs. The exponential response is an approximation, not an XP benchmark. Consider empirical density variation along each orbit next.
- Cross-fitted boosting teacher lost validation selection in all six fits. Combined validation seven-day median improved from 535 to 526 km but P90 worsened from 2690 to 2870. Consider learning a conditional dispersion or robust drag derivative from trees instead of phase, especially near angle wrap.
- Results are for 155–300 km initial perigee with later catalogue matches. Cosmos1408 supplies 383 of 662 pooled seven-day cases. Only two collision cases at seven days. Pooled P90 fell from SGP4 224/1920/7000 to 203/1815/6321 km, combined one-day P90 rose from 235 to 273. No invalid transfer forecasts. Keep initial state, model variant and history fixed across horizons in deployment.

## MSIS calibration
- Keep the earlier transfer model for comparison. The validation objective rewards lower tail errors and can sacrifice median performance. Seven-day Cosmos2421 improved to 2528 km and remains above 2440 km for SGP4. Collision one-day and Cosmos2421 three-day also trail SGP4. Avoid selecting a model per horizon on these results.
- Investigate how much improvement comes from using a lower effective scale height versus time and latitude variation. Compare a constant-height control and a daily profile using issue-time weather forecasts. Reserve new events for a locked evaluation.

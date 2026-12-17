# Learning when to correct SGP4 for orbital debris

## From the catalogue to a forecast

A TLE describes mean elements fitted under a particular dynamical model. The epoch, inclination $i$, ascending node $\Omega$, eccentricity $e$, argument of perigee $\omega$, mean anomaly $M$, mean motion $n$ and drag term $B^*$ determine the starting forecast. Use a compatible SGP4 implementation to recover the state. Direct conversion of the printed elements to an osculating Kepler orbit skips model-specific corrections.

1. **Initialization.** Convert mean motion from revolutions/day to radians/minute. A Kepler estimate $a_1=(k_e/n)^{2/3}$ in Earth radii is refined to account for oblateness. SGP4 recovers corrected mean motion and semimajor axis. Its initialization also selects simplified low-perigee terms and the deep-space branch for orbital periods of at least 225 minutes.
2. **Secular evolution.** To first order with $p=a(1-e^2)$, the node rate is approximately $-\frac32 J_2 n(R_E/p)^2\cos i$. The perigee rate is approximately $\frac34 J_2 n(R_E/p)^2(5\cos^2 i-1)$. SGP4 includes additional terms and secular drag. These equations explain the geometry and do not replace the code.
3. **Drag.** In a numerical model, $\mathbf a_D=-\frac12 C_D(A/m)\rho\lVert\mathbf v_{rel}\rVert\mathbf v_{rel}$. The idealized SGP4 convention is $B^*=\rho_0 C_D(A/m)/2$ in reciprocal Earth radii with consistent units. In practice B-star is fitted, can be negative and can absorb model and tracking errors. TLE mean-motion derivatives are unused by SGP4. A median B-star experiment changes only that coefficient and reinitializes SGP4 with the last TLE's other inputs. The resulting element set has not been refitted to observations.
4. **Periodic terms and output.** SGP4 applies long-period corrections, solves a modified Kepler equation iteratively, and restores short-period corrections before forming position and velocity in TEME. We use the sgp4 package, WGS72 constants and the same epochs and Astropy GCRS transformation as the catalogue reference.
5. **Where errors accumulate.** For nearby orbits $\delta n/n\approx-3\delta a/(2a)$. A small persistent bias in mean motion accumulates phase as $\delta M\approx\delta n\,t$. An error in the rate of change of mean motion also introduces a term proportional to $t^2$. This motivates an angular correction. With wrapped phase the number of missed revolutions is unknown.

[Spacetrack Report 3, section 6](https://celestrak.org/NORAD/documentation/spacetrk.pdf) · [Vallado et al. implementation and test cases](https://celestrak.org/publications/AIAA/2006-6753/) · [CelesTrak TLE fields](https://celestrak.org/columns/v04n03/)

## What ML changes

Freeze each fragment's latest prefix fit and independently forecast to the requested time. In the predicted frame let $\hat R=\mathbf r/\lVert\mathbf r\rVert$, $\hat N=(\mathbf r\times\mathbf v)/\lVert\mathbf r\times\mathbf v\rVert$ and $\hat T=\hat N\times\hat R$. The **training** target for a later catalogue position $\mathbf y$ is

$$
\delta=\operatorname{atan2}(\mathbf y\cdot\hat T,\mathbf y\cdot\hat R).
$$

The test-time model uses only prefix features. Its scalar output $d$ is clipped to ±0.10 radians, an engineering choice corresponding to about 700 km along an orbit of radius 7,000 km. We form

$$
\mathbf r_c=\lVert\mathbf r\rVert(\hat R\cos d+\hat T\sin d).
$$

Zero correction exactly recovers SGP4. The rotation keeps the predicted radius and plane. It cannot correct a bad radius or inclination. It yields an endpoint position, with no dynamically consistent corrected velocity, new TLE, or continuous trajectory. Each horizon uses a separate fit. The ±1 day target tolerance (±12 hours at seven days) gives a small spread of actual lead times within each model.

| Method | Forecast used | Inputs to learner |
|---|---|---|
| base | Latest SGP4 | None |
| smooth | Prefix median B-star | None |
| basic | Latest plus phase | Mean altitude proxy, eccentricity, inclination, previous completed day's flux, Ap, final Kp, latest B-star |
| history | Latest plus phase | Basic plus median, median absolute deviation and half-prefix change of B-star, count and time span |
| combined | Smoothed plus phase | Same as history |

Fit histogram gradient boosting to the clipped phase target with absolute loss, 80 iterations, learning rate 0.05, seven leaves, minimum 40 samples per leaf, L2 penalty 1, seed 42, no early stopping. The model sees neither ID nor cloud name. Altitude and weather can still identify an event indirectly. Folds exclude **all** test-event fragments, including both parents of the 2009 collision. Only the Cosmos-1408 evaluation trains entirely on earlier events. Each test object contributes once per horizon. Do not treat repeated horizons as independent observations.

## Exploratory forecast pooling

After inspecting the first results we tried constraining corrections to a fragment's own historical forecasts. Propagate up to seven most recent prefix TLEs to the same future time. Compute signed angular offsets in the latest prediction's plane in TEME. Reject candidates with SGP4 errors or endpoint altitude outside 120–2,100 km. Use zero shift if the latest candidate fails that screen or fewer than three remain. Clamp the median offset $s$ to ±0.10 radians. Compare $s$, $s/2$ and $ws$ against zero shift. A second boosted model predicts $w$ from candidate count, angular spread, shift, time span, normalized B-star deviation and dispersion, eccentricity and altitude. Train against $\mathrm{clip}(\delta/s,0,1)$ where $|s|>10^{-8}$ radians. This loss gives small shifts the same influence as large shifts. The model can abstain by returning zero. Candidate spread is not calibrated uncertainty.

## Relationship to existing work

[Acciarini, Baydin and Izzo](https://arxiv.org/abs/2402.04830) describe differentiable SGP4 with neural corrections. A [multimodal residual approach](https://www.sciencedirect.com/science/article/pii/S0094576526007368) and [hybrid TFT-SGP4 forecasting](https://www.sciencedirect.com/science/article/pii/S0094576526007241) are relevant prior art. These are abstract-level leads for full-text comparison. No priority claim for combining SGP4 and ML is justified. Our narrower question is whether event-held-out debris forecasts benefit from a constrained correction under limited history and variable catalogue coverage.

## Reproduction

From the project root with the existing .deps on PYTHONPATH, run the modules in this order after the catalogue reference. Each line can be resumed separately. Preserve versioned directories when changing the model.

~~~powershell
python -m research.sgp4_states
python -m research.phase_ml
python -m research.tle_pool
python -m research.area_extension
python -m research.audit_hybrid
~~~

[Phase scores](results/sgp4-hybrid-v1/phase/summary.csv) · [Pooling scores](results/sgp4-hybrid-v1/pool30/summary.csv) · [Catalogue coverage](results/catalogue-reference/summary.csv)

The area experiment separately needs the previous 192-object extension. No area estimates feed the phase learner. A failure of the original SGP4 propagation remains outside the scored cohort. Smoothed SGP4 falls back to the original forecast on an SGP4 error code. Raw extreme states remain visible. Only load locally generated joblib models from trusted runs.

## Same-event adaptation

For each event we separately fit the basic and history regressors using labels dated at least seven days before a cutoff at 90 days after the breakup date (UTC midnight). Test origins must fall on or after the cutoff. There is one forecast per ID, so an earlier training fragment cannot reappear as a test fragment. The seven-day gap reduces reliance on immediately available labels but does not establish historical publication times. A constant training median phase provides a simple bias correction. Cross-event predictions on exactly these IDs remain available as an offline diagnostic. Run these after the phase experiment.

~~~powershell
python -m research.event_adaptation
python -m research.adaptation_audit
python -m research.hybrid_figure
python -m research.forecast_demo 51512
~~~

The historical demo reads the prefix and previous weather, forecasts at exactly 30 days by default, and writes both positions in GCRS kilometres. Use --cut 60, 90 or 120. Only use objects whose origin follows that cutoff and which were outside its training set. The demo needs no later position. For scoring, use the actual catalogue lead time with --days between 29 and 31. The angle replay and resulting position errors agreed with the stored evaluation for IDs 30940, 34846 and 51512 at their label epochs.

[Local and transfer comparisons](results/sgp4-hybrid-v1/adaptation/summary.csv) · [Resampling audit](results/sgp4-hybrid-v1/adaptation/verified.csv) · [Comparison plot](results/sgp4-hybrid-v1/comparison.pdf)

## From drag to an effective area per unit mass

The existing fixed and density-only controls assign 0.02 m²/kg to every object. The original encoder and joint modes have a Deep Sets branch giving each object its own offset, with seed-0 comparisons in Sections 10 and 11 of the internal manuscript. This study adds two simpler object-specific estimates with no learned density multiplier. Both use the same numerical force model, including the same effective area for radiation pressure. Tumbling, optical properties, Cd and density errors can therefore enter the fitted area. Do not infer fragment mass or shape from these estimates.

**Short arcs.** Fit a constant area per mass to the first eight eligible consecutive prefix arcs of 10 minutes to 24 hours by bounded scalar least squares on endpoint positions. Use persistence at each arc start, with a free forecast from the final prefix observation. The search interval is 0.002–0.2 m²/kg. No usable arc or a failed fit triggers the original reference. Report endpoint hits, because weak drag can leave a wide range of plausible estimates.

**Orbit decay.** We added this diagnostic after seeing frequent boundary hits. Let $a$ be the mean semimajor axis from each initialized TLE. For specific energy $E=-\mu/(2a)$, drag alone gives

$$
-\dot a = C_D(A/m)\frac{a^2}{\mu}\rho\|\mathbf u\|(\mathbf v\cdot\mathbf u),
\qquad \mathbf u=\mathbf v-\boldsymbol\omega_E\times\mathbf r.
$$

Approximate daily loss at the reference area by averaging 32 equally spaced eccentric anomalies with time weights $1-e\cos E_a$ and four local times using NRLMSIS 2.0. Use the latest prefix TLE at each UTC day start, with the first fit for the initial partial day. Integrate from the first record up to each prefix time. The resulting reference loss vector $x$ is in metres. Centre $x$ and the measured mean semimajor axes $a$ to obtain $x_c,a_c$. Fit the ratio $q=(A/m)/0.02$ by minimizing $\lVert a_c+q x_c\rVert^2+\sigma^2(q-1)^2$. Thus

$$
q=\frac{\sigma^2-x_c^Ta_c}{\sigma^2+x_c^Tx_c}.
$$

Clamp the resulting area to the same interval. A weak signal pulls the estimate toward 0.02. The forecast uses a provisional 100 m penalty scale. The 30 and 300 m alternatives test sensitivity of estimates only. These are engineering choices, without independent calibration. The mean elements are correlated fits, secular changes may have sources other than drag and the sampling omits longitudinal structure. SATCAT radar size is examined only after forecasting because its availability at the historical origin is unknown and radar cross section is not geometric area.

[Area coverage](results/sgp4-hybrid-v1/area-coverage.csv) · [Radar-size audit](results/sgp4-hybrid-v1/area-size.csv) · [Matched errors](results/sgp4-hybrid-v1/area-summary.csv)

The 100 m fit reached 7 bounds in 162 estimates. Using 30 m and 300 m gave 13 and 5 respectively. On the 2009 event the median estimate moved from 0.03876 to 0.02024 m²/kg across those penalty extremes. For Cosmos-1408 the corresponding values were 0.07062 and 0.07006. Its small and medium radar classes had median estimates of 0.0565 and 0.0735 respectively, with only 12 and 47 objects. Class alone cannot resolve the physical ambiguity.

Run python -m research.energy_followup for the separately selected [64 further Cosmos-1408 objects](results/energy-followup/complete.json). The original and follow-up samples each have fewer than half of their matched objects improving on SGP4. See manuscript sections 8–9 for the full interpretation.

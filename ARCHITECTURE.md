# Physics-Informed Neural ODE Modeling Of Satellite Collision Debris

## S25 working paths

- [Propagation](research/propagation.py) reads historical TLE pairs, obtains each epoch state with SGP4 and transforms TEME to GCRS. The S09 design and S07 bounded solver estimate phase, semilatus rectum and shared effective area. S25 exposes active bounds. The guarded S13 branch reads the portable double-precision encoder weights and source-only normalization, applies the two-seed physical average on valid fits and leaves fallbacks intact. Both use the S19 free trajectory readout with fixed forces and 60 s steps. Optional scenarios perturb daily log-density profiles for the default trajectory. The example uses constant weather.
- [Breakup](research/breakup.py) uses early Cartesian observations and a parent state in its own synthetic force model. Independent estimates feed a shared epoch and optional robust refinement.
- [Encounter](research/encounter.py) takes a pair of inertial states and a joint covariance. It compares a projected plane integral with sampled two-body closest approaches in a finite window.
- These interfaces are intentionally separate. Coupling them quantitatively would require consistent force models, parent and tracking data, uncertainty calibration and cross-object covariance. See [the final audit](S25_REVIEW.md) and [commands](GETTING_STARTED.md). Earlier experiments below document the development sequence.


## Research question

Can a density correction shared across tracked fragments reduce unseen-cloud position error beyond the same equations with fixed drag? The catalogue branch starts after tracking begins. The [synthetic simulator](SIMULATOR.md) starts at a known release and tests whether individual velocity changes and effective drag can be recovered. Both use the same numerical orbit equations. The synthetic branch currently disables learned corrections to establish a physical baseline. [S23](S23_RESULTS.md) adds a shared release-time inverse solver with optional outlier refinement. [S06](S06_RESULTS.md) tests closest-approach geometry. [S24](S24_RESULTS.md) propagates joint Cartesian covariance to closest approach and checks finite-window contact using simulated two-body trajectories. Impact physics and operational risk remain outside these controlled results.

```mermaid
flowchart TD
 A[Historical SATCAT membership] --> B[Cached GP histories]
 B --> C[SGP4 at each epoch · TEME to GCRS]
 C --> D[Split by cloud before fitting]
 D --> E[First 14 days per fragment]
 E --> F[Deep Sets · positive effective area per mass]
 E --> G[Initial equinoctial state]
 H[GFZ definitive weather] --> I[NRLMSIS orbit average]
 H --> J[Shared density network]
 I --> K[Positive corrected density]
 J --> K
 F --> L[Differentiable force model and RK4]
 G --> L
 K --> L
 L --> M[Training arcs · position loss and priors]
 M -. training clouds only .-> F
 M -. training clouds only .-> J
 L --> N[Free forecast · 30, 90, 180 days]
 D --> O[Later catalogue states · labels only]
 O --> P[Paired error and coverage report]
 N --> P
 Q[ESA CDMs] --> R[Encounter plane Gaussian integral]
 R --> S[Compare log probability with ESA risk]
```

## Interfaces and assumptions

1. Prefer the setup planner's historical SATCAT over the older CelesTrak-only list. Keep decayed objects until decay. Curate the membership map and record exclusions. Use the planner's event dates and roughly 14 months of cached history. Keep catalogue IDs as strings. All epochs UTC, distances in metres, time in seconds, angles in radians, mass in kg.
2. SGP4 evaluates each GP fit at its own epoch. Transform position **and** velocity to GCRS. TLE-derived states are noisy proxies. Do not extrapolate an initial TLE to create labels. Restrict the first experiment to one forecast origin per fragment. Use a fixed prefix and leave future observations out of all features.
3. Integrate modified equinoctial elements (p, f, g, h, k, L) with true longitude. Resolve perturbations into radial, along-track and orbit-normal components. Central gravity supplies the Kepler term. Include J2, differential Sun and Moon gravity, cannonball sunlight pressure with cylindrical shadow and drag relative to rotating air. Approximate the pole by GCRS z. Singular near exactly retrograde orbits. Validate against Cartesian references before interpreting long arcs.
4. Approximate background density by an orbit average over sampled latitudes and longitudes at several heights. Interpolate log density at propagated height. This keeps the integrator differentiable without backpropagating through Fortran. Use previous-day flux, causal trailing 81-day flux mean and daily Ap. Compare frozen inputs with retrospective recorded weather. A trailing average deliberately differs from the centered climatology. Historical definitive values ignore publication delays.
5. A shared MLP returns a bounded log correction initialized to zero. Deep Sets pools time-tagged prefix measurements and returns a bounded log offset from an explicit A/m reference. Fixed Cd. Drag measures the product of density, Cd and A/m. Penalizing offsets limits drift but cannot establish unique physical recovery. Verify with known synthetic parameters and an independent density anchor before making that claim. Replace the provisional reference with a documented NASA prior before the final study.
6. Restart short training arcs from observations. No resets during evaluation. Evaluate at the nearest observed epoch within a declared tolerance, reporting actual elapsed time. Include missing horizons and integration failures in coverage counts. Do not present ensemble spread as calibrated uncertainty.
7. ESA is an independent check on a fixed integral. Both position covariances must share axes before addition. Without a verified rotation and radius convention, label comparisons exploratory. The competition forecasting score is a different task.

## Evaluation contract

Keep four leave-one-cloud-out folds and five seeds (0–4). Add a joint 2009 holdout since the two parents share weather and a collision. Freeze choices before looking at test errors. Use persistence as primary, observed weather as diagnostic. Report median and mean Euclidean error in km per fold and horizon, counts, paired differences and spread over seeds. Proposed gate for a pilot designated in advance (Cosmos-1408) is lower median 30-day error for density-only than fixed on identical objects with complete integration. No decision if coverage differs or no pairs. Record failures and all other horizons regardless. A pilot used for tuning loses confirmatory status.

Compare fixed, density-only, encoder-only and joint under identical forces. Follow with prefix least squares, boosted residuals and a pure sequence baseline. Run force ablations separately. J3/J4, tesseral terms, albedo, infrared, tides, relativity, stochastic density and full uncertainty calibration belong to later validation. See TASKS.md for implementation status.

## Source trail

Local handoff sections 3–8 define the science. The setup planner narrows the data scope. The columns document defines the source fields. The literature notes and older long-form notes provide hypotheses, not verified results. See [GFZ layout](https://kp.gfz.de/app/format/Kp_ap_Ap_SN_F107_format.txt), [pymsis inputs](https://swxtrec.github.io/pymsis/reference/generated/pymsis.calculate.html), [ESA schema](https://kelvins.esa.int/collision-avoidance-challenge/data/) and [ESA archive](https://zenodo.org/records/4463683).

## SGP4 and fragment-specific drag extension

See [the hybrid study](SGP4_STUDY.md) for mathematical details. The original ODE experiments remain reproducible. We now evaluate two additional paths.

~~~mermaid
flowchart LR
 P[14-day observed prefix] --> S[Latest SGP4]
 P --> H[Drag history and past weather]
 H --> L[Bounded phase regressor]
 S --> R[Rotate predicted position]
 L --> R
 P --> A[Short arcs or regularized orbital decay]
 A --> N[Numerical force model with per-object effective area]
 S --> M[Same ID and epoch evaluation]
 R --> M
 N --> M
 Y[Later catalogue fit] --> M
~~~

For supervised training, the phase label is computed only on training objects. At inference the later fit is excluded. Models trained on other events and models trained on earlier fragments within an event have separate folders and interpretations. The phase model is an endpoint corrector. The numerical path provides a continuous dynamical model. Keep their validation separate until a combined method has an explicit rule for selecting or blending them.

## Implemented alternatives for replication and transfer

The [compiled solver](research/compiled_orbit.py) and [scoped execution context](research/seed_engine.py) run the original ODE experiment under a separate tag. Reference replays and gradient checks are described in [the supplement](SEED_AND_ENCODER_STUDY.md).

The second encoder uses prefix observations → daily energy prior and time-tagged sets → masked mean and context network → weights over five bounded areas → weighted log area averaged across seeds → a fresh numerical forecast. Future endpoints enter only the training and validation cost tables or final evaluation. The second encoder uses the fixed atmosphere. The original joint density model remains a separate comparator. Estimated areas absorb force and state error and need independent calibration before physical interpretation.

## Adaptive SGP4 and error radii

The [rolling study](ROLLING_RESULTS.md) adds a separate path from dated element histories to SGP4, candidate angular adjustments and a quantile estimate of the uncorrected discrepancy. The temporal selector reads completed windows with a five-day label embargo. The error model estimates a radial bound on the magnitude of a position discrepancy. It does not estimate physical fragment size, orbit covariance or collision risk. The review ranking uses a fixed horizon and includes histories that lack a subsequent catalogue match. Unavailable forecasts are recorded separately.

## Transfer to new launch groups

The [confirmation study](CONFIRM_RESULTS.md) reuses the fitted H03 trees. Before joining labels it ranks eligible histories at the exact 30-day endpoint. Additional controls use absolute B-star, altitude and a restricted selector. DMSP F13 tests two distinct combinations, equal-weight rank averaging for review priority and calibrated geometric pooling for discrepancy size. Keep their metrics separate.

## Annual comparisons

The [annual pipeline](CALENDAR_RESULTS.md) separates extraction, quality control, timed feature construction, historical calibration, frozen annual evaluation and independent raw replay. Per-window decision receipts precede scoring. A separate prior-period adjustment uses matured errors from each group, with no target-year fitting.

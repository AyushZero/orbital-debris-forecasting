# Physics-Informed Neural ODE Modeling of Satellite Collision Debris

[Four-slide handout](FIRST_REVIEW.pdf) · [Aggregate results](examples/first_review/) · [Deferred questions](TASKS.md#after-the-first-review)

## Opening

Two forecasts can disagree on where a particular fragment is and still agree on how the cloud is distributed. We therefore ask two questions. Can a shared atmospheric correction and a separate area-to-mass ratio for each fragment improve the distribution of a held-out breakup over fixed-drag physics? Can we also consistently beat SGP4 on individual positions?

The strongest result so far is the value of fragment-specific drag. The 180-day probabilistic cloud improves on fixed drag across all four reported metrics. The engineering result depends on when we start the forecast. Consistent superiority over SGP4 remains open.

## How to present the four slides

1. **What the network learns.** A set encoder reads a short history of orbital elements. Its outputs govern effective area per unit mass, initial drag and how quickly drag responds to changing conditions. The physics equations advance the orbit. The continuous blend combines two sets of learned controls according to the projected orbital decay relative to an atmospheric scale height. Five paired training seeds contribute to the forecasts.
2. **What counts as a fair comparison.** Hold out Fengyun-1C, the 2009 collision or Cosmos-1408 in turn. Iridium-33 and Cosmos-2251 always travel together through the split. Original starts depend on each object's first qualifying history. Synchronized starts use day 120 after breakup, with common target dates. The panels differ in membership and timing, so differences between panels cannot be attributed solely to synchronization. Later catalogue elements provide position references. Independent precise tracking remains a separate validation task.
3. **Why both cloud outcomes matter.** The centroid is the cloud's average position. Wasserstein-1 (W1) measures the average displacement needed to align distributions. Cartesian W1 averages the three one-dimensional axes, while angular W1 respects wraparound. At 180 days the probabilistic mixture improves angular and Cartesian W1 over SGP4, while SGP4 places the centroid more accurately. At 90 days SGP4 also wins on angular W1.
4. **What the ablation establishes.** With the same memory and initial drag, changing from constant A/m to estimated A/m reduced the synchronized 180-day median from 5,244 to 2,766 km under external calibration. Applying calibration alone to constant A/m worsened the median from 5,022 to 5,244 km. These are controlled changes to frozen predictors. The separate fixed-drag benchmark on slide 2 has different dynamics.

## Questions to expect

**Why does phase matter?** A persistent error in mean motion accumulates over many orbits. A final angle can look right after an extra revolution. The phase experiments therefore compared cumulative turns, intermediate mean motion and circular losses. The individual angular term helped synchronized positions more consistently than the cloud harmonic term. [Phase evidence](examples/first_review/winding_longitudinal.csv) · [Loss comparison](examples/first_review/ident_selection.csv)

**Did we recover physical A/m?** Drag depends on the product of atmospheric density and effective area per unit mass at fixed drag coefficient. In a numerical check, multiplying area by 1.25 and dividing density by 1.25 left the 180-day positions essentially unchanged. External measurements constrain the density scale. They cannot establish the true area of each fragment. [Scale check](examples/first_review/ident_scale.csv)

**How were atmospheric measurements used?** We compared [CHAMP and GRACE-A accelerometer densities](https://zenodo.org/records/13287614) and [ESA Swarm-A and Swarm-B orbit-derived densities](https://swarm-diss.eo.esa.int/) with MSIS at the observed locations. The main calibrated model uses lagged 28-day and 84-day windows. The follow-up interpolated between two heights. Only 366 of 1,480 synchronized day-180 initial perigees fell between the reference heights. That version reached 2,949 km versus 2,766 km with the earlier calibration. [Altitude comparison](examples/first_review/alt_trajectory.csv) · [Height coverage](examples/first_review/alt_support.csv)

**Which event still fails?** On synchronized day 180 the calibrated blend improved on SGP4 for three populations, but Cosmos-1408 reached 9,970 km versus 8,934 km. All 1,480 central forecasts remained valid. Some probabilistic paths still exited prematurely. Position errors include a 20,000 km penalty for failures. The 180-day cloud comparison uses 1,459 objects valid across all compared paths. This excludes difficult cases. Available catalogue targets also favor trackable survivors.

**Can we use the uncertainty for conjunction decisions?** No. At 180 days nominal 80% position regions covered 59% of synchronized stable targets. A separate radius estimate based on SGP4 errors from other families approached 81% in the altitude study but required a median radius of about 6,050 km. This changes region size only. True decay timing, physical A/m and collision probabilities still require independent validation. [Raw coverage](examples/first_review/coverage.csv) · [Radius comparison](examples/first_review/alt_coverage.csv)

**How strong is the evidence?** Bootstrap intervals resample objects within each parent. They quantify variation on these panels. Three reused event families cannot establish performance on a new breakup. The earlier [short-range, low-perigee study](NATIVE_STUDY.md) had a different population and horizon. Keep its 1–7 day numbers separate.

## Evidence and reproduction

- [Trajectories](examples/first_review/trajectory.csv) use the pooled median across objects. [Paired intervals](examples/first_review/paired.csv) give differences of medians in km. Negative favors the named model.
- [Cloud geometry](examples/first_review/geometry.csv) uses the stable group on slide 3, averaged equally over four populations. The mixture pools 25 samples per object. Slide 2 uses central predictions. [A/m ablations](examples/first_review/factor_trajectory.csv) use a separate matched intervention.
- The tracked CSVs contain aggregates only. From the repository root with the research dependencies installed, run `python tools/first_review.py` to regenerate the handout offline. Run `python -m pytest -q tests` for the project tests. The [existing demonstration commands](GETTING_STARTED.md) use synthetic examples. They do not reproduce the catalogue study.
- Full research reruns require the local histories, atmospheric caches and previous fitted controls. The [research log](BLACKBOARD.md) and [task history](TASKS.md) record the experiments and their limitations. No new default model was selected.

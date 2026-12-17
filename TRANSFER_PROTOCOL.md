# Evaluation on additional debris clouds

## Question

Can one set of frozen weights trained on the 2007 and 2009 clouds improve on the shared fixed-force model for later events? The Cosmos-1408 pilot fold already had all four variants before we selected these events. Reusing it ensures a chronological test and the same weights on every additional event. This is a retrospective, exploratory check. The new events did not drive the original training, but the earlier pilot results informed this research direction.

## Data and chronology

The [NASA Orbital Debris Quarterly News, June 2021](https://www.nasa.gov/wp-content/uploads/2026/11/odqnv25i2.pdf) dates the NOAA 17 breakup to 10 March 2021 around 07:11 UTC and Yunhai 1-02 to 18 March around 07:41 UTC. [NASA's account of the CZ-6A upper-stage breakup](https://www.nasa.gov/wp-content/uploads/2026/11/odqnv27i1.pdf) places it around 05:24–05:29 UTC on 12 November 2022. Use the later endpoint of that interval. These events have different causes. The study treats the task as post-breakup trajectory forecasting, without claiming that the clouds are all products of collisions. The two March events share space-weather conditions.

Require the name and launch designator in the local historical SATCAT snapshot, type DEBRIS, matching ID on both TLE lines and successful propagation at the element epoch. Exclude records after the recorded decay day, retain the first usable observation per object and epoch, exclude pre-existing objects and limit each primary archive to 426 days starting at the event. The isolated 2022-only CZ-6A snapshot was extracted first and retained as a coverage check. The 2023 archive extends that cohort. Never add their counts together.

| Event | Membership filter | Entries | Tracks | Distinct states | Eligible 7d | Eligible 30d |
|---|---|---:|---:|---:|---:|---:|
| NOAA 17 | 2002-032, NOAA 17 DEB | 115 | 114 | 50,184 | 97 | 106 |
| Yunhai 1-02 | 2019-063, YUNHAI 1-02 DEB | 37 | 37 | 18,272 | 27 | 28 |
| CZ-6A | 2022-151, CZ-6A DEB | 800 | 793 | 345,999 | 656 | 672 |

The NOAA 17 set excludes catalogue entry 38555, which preceded the March event. The later archive contains no tracks for seven CZ-6A entries within the observation window. The 2022-only CZ-6A selection yielded 332 eligible seven-day cases and no 30-day cases. The full data include 780 eligible seven-day labels and 806 eligible 30-day labels across three events. A fragment may have labels at both horizons. The supplied SATCAT snapshot and condition of surviving to a later fit both influence the sample.

## Evaluation rules

Start at the final observation within 14 days of the first accepted fit. Require at least three observations spanning seven days and the full prefix window within the archive. Score the closest fit to day 30 within ±1 day, and separately day 7 within ±12 hours. Propagate to the actual label epoch. Report a sensitivity restricted to complete target windows. Use last completed weather for future propagation. Weather for the orbit-decay estimator is restricted to prior completed days within the prefix.

Compare fixed area, learned density only, learned area only, joint area and density, the regularized prefix orbit-decay estimate and last-fit SGP4. Keep all integration failures and compute paired metrics only on the common success set. Report each variant's own available-case median alongside matched metrics. The six methods give predictions for a future catalogue state, which itself comes from a later SGP4 fit. None provides independent position truth. The physical interpretation of the estimated area remains conditional on the assumed drag coefficient, atmosphere and radiation pressure.

## Reproduction and checkpoints

Run from the project root in the configured environment. Keep the input archives under data/raw/space-track. The full cohort scores require the existing Cosmos-1408 pilot checkpoints. Preparation outputs go to separate directories, leaving the original training index intact.

~~~powershell
$env:PYTHONPATH = '.deps'
python -m research.cz6a_data
python -m research.transfer_score cz6a-v1
python -m research.transfer_data
python -m research.transfer_score noaa17
python -m research.transfer_score yunhai
python -m research.transfer_data --supplement
python -m research.transfer_score cz6a
~~~

Each scoring command uses one atomic file per object and can be repeated after interruption. A helper process can compute a disjoint slice with the identical function after the scoring manifest exists. The main process reads the complete set in order and writes the only summary. For a straightforward replay the commands above suffice.

[NOAA 17 coverage](results/noaa17-426d/prepared.json) · [Yunhai coverage](results/yunhai-426d/prepared.json) · [CZ-6A coverage](results/cz6a-426d/prepared.json) · [Original short window](results/cz6a-v1/prepared.json)

## Verification and secondary controls

Run the following after all three 426-day cohorts have been scored. The external control experiment also needs the existing training-median control files for the Cosmos-1408 fold and the frozen 30-day phase models. The controls were added after inspecting the main results.

~~~powershell
python -m research.verify_transfer
python -m research.ablation_paper external
python -m research.transfer_figure
python -m research.external_controls --workers 3
~~~

The verification recalculates the label index for each object, checks the original training tracks ended before each event, recomputes each network area from its prefix and reproduces every raw SGP4 score. Median changes use 5,000 paired object bootstrap samples per event with seed 42. Correlated weather and common weights limit interpretation. The descriptive intervals do not estimate prediction uncertainty for individual fragments.

The frozen constant control substitutes one training-derived area for every object while retaining each variant's other weights. The SGP4 corrections use the previously fitted 30-day basic and history regressors from the Cosmos-1408 holdout. The history branch incorporates prefix B-star variation and cadence. Neither regressor is refitted to the new data. All predictions use the same label epoch per object.

[Verification table](results/transfer-audit/verified.csv) · [Figure](results/transfer-audit/comparison.pdf) · [Control study](results/external-controls/summary.csv)

# E10 | Internal manuscript review

## Claim checks

- Reference 1, pp. 2–7. Izzo, Acciarini and Biscani train lightweight atmosphere models and evaluate their use in orbit integration. This supports the learned-atmosphere motivation. [Full text](https://arxiv.org/pdf/2405.19384)
- Reference 2, pp. 3–6. Camporeale describes fitting ballistic coefficients and using calibration spheres and accelerometer densities to constrain absolute scale. The method is a reanalysis. It does not establish that our prefix estimates recover physical fragment areas. [Full text](https://arxiv.org/pdf/2611.02103)
- Reference 8, pp. 5–6. Acciarini and colleagues use learned input and output corrections around differentiable SGP4. Claims of novelty for combining SGP4 with ML would be too broad. Our uncertainty comparison concerns transfer of catalogue error radii. [Full text](https://arxiv.org/pdf/2402.04830)
- References 10–12. NASA's March event report identifies NOAA 17 and Yunhai 1-02. The 2023 report identifies the CZ-6A upper-stage breakup. The NASA breakup inventory lists Resurs O1, 1994-074A, on 27 August 2020. These checks support launch associations and dates. Individual debris membership still follows the recorded filter. [March report](https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/odqnv25i2.pdf#page=1), [CZ-6A report](https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/odqnv27i1.pdf#page=1), [inventory, Table 2.1](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=45)
- Reference 13. Table 1 provides NORAD IDs and independent area-to-mass ratios for the three calibration satellites. Our drag coefficient, time period and sampling differ. [Source article](https://doi.org/10.1029/2025AV002079)

These are targeted checks of the relevant passages. A complete editorial and bibliographic review remains with the authors.

## Reproducibility

A second Python 3.11 environment was created under .repro-g on the same computer with the project requirements. With PYTHONPATH cleared it passed 56 tests with an Astropy cache warning and reproduced all seven H16 prediction series. It also refit the H18 learner and reproduced the primary scores and bootstrap results. This used cached project data and the same hardware. The full historical preprocessing and propagation pipeline has not been rebuilt on another machine.

[Installed packages](results/g-v1/isolated-lock.txt) · Tests (local log) · [H16 rehearsal](results/g-v1/isolated-rehearsal.log) · [H18 audit](results/h18-v1/isolated-audit.log)

~~~powershell
$env:PYTHONPATH=''
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
.\.repro-g\Scripts\python.exe -m pytest -q tests
.\.repro-g\Scripts\python.exe -m research.h17_transfer rehearse
.\.repro-g\Scripts\python.exe -m research.h18_audit
~~~

## Remaining decisions

The paper is an internal draft. The team must confirm authorship, choose a venue, review the source and redistribution terms, and authorize any Planner changes or submission. Keep the 2026 outcome blank until its data, timing inventory and replay can be checked.

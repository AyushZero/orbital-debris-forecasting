# S06 | Controlled closest approach

The [protocol](S06_PROTOCOL.md) defines a known crossing geometry and two spherical radii summing to 0.5 m. Run python -m research.s06_encounter to reproduce the [eleven cases](results/s06-v1/encounters.csv). These cases use prescribed two-body states. No estimated debris trajectories enter the calculation.

All nine interior tests recovered the known closest approach at 103.25 s within 0.0001 s and the known minimum separation within 1 mm. The two exterior tests selected the correct window boundaries. These tolerances assess the numerical geometry on ideal circular orbits.

| Angle between orbital planes | Relative speed, m/s | Closest 60 s sample for the 0.1 m pass |
|---|---:|---:|
| 0.1° | 13.29 | 222.54 m |
| 30° | 3940.58 | 66.00 km |
| 90° | 10765.85 | 180.32 km |

The coarse samples missed all three geometric contacts. Refinement found all three and correctly excluded the six 1 m and 10 m interior passes. The grid check was deliberately offset from the crossing. These counts are a constructed example, with no estimate of real screening sensitivity. A root search using radial range rate can miss multiple extrema within a bracket. More general perturbations, multi-pass validation, physical sizes and independently validated relative-state uncertainties remain open. The current results do not estimate collision probability or impact damage.

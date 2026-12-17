# H06 selection and H07 independent-group replay

Frozen 13 December 2026 before scoring any of these groups. This is a local analysis plan, with no external preregistration. We use new objects and groups under retrospective catalogue access. They are long-tracked survivors, unlike a freshly catalogued cloud. The calendar overlaps the earlier CZ-6A study and weather is shared. These tests address transfer across objects and orbital regimes, without claiming a future calendar replication.

## Selection and provenance

From the [launch and exact debris name inventory](results/confirm-v1/inventory.csv), exclude previously used launches. Retain large identifiable groups with histories expected across 2022–23. Use the first two remaining groups by possible membership, NOAA 16 and Cosmos 1275, plus Fregat for an eccentric upper-stage comparison. Hold DMSP F13 aside for the later B-star study. The archived catalogue can establish association by name and launch, not causal attribution of each fragment. No selection on forecast performance.

| Role | SATCAT launch and exact name | Historical event |
|---|---|---|
| H07 payload | 2000-055 NOAA 16 DEB | [25 November 2015, NASA](https://ntrs.nasa.gov/api/citations/20250002783/downloads/ECSD2025_Radar_Obs_Manis_Presentation.pdf#page=21) |
| H07 payload | 1981-053 COSMOS 1275 DEB | [24 July 1981, NASA](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=222) |
| H07 upper stage | 2011-037 FREGAT DEB | [8 May 2020, NASA](https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/odqnv25i1.pdf#page=9). The launch also has an [earlier event](https://orbitaldebris.jsc.nasa.gov/library/hoosf_16e.pdf#page=48). Treat it as a launch group. |
| Reserved | 1995-015 DMSP 5D-2 F13 DEB | [3 February 2015, NASA](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=442) |

Use TLE epochs in the 426 days starting 1 October 2022 UTC. Keep the first record per ID and epoch in annual order, excluding entries beyond the catalogue decay day. Each group's timing audit must yield at least 50 distinct matched IDs and at least six windows with 20 or more matched IDs. Otherwise flag insufficient coverage and do not substitute a group after observing errors. The reserved group can undergo timing and ID checks only before H07 finishes. Minimum five-day gap from the last calibration label and from each preceding local window to the next forecast. Require disjoint catalogue IDs against previous rolling groups.

## Frozen comparisons

Replay the [H01 policy](ADAPTIVE_SGP4.md) with the [H03 global embargo](ROLLING_RESULTS.md) and existing fitted trees, 592 calibration pairs and unchanged thresholds. Never refit on these groups. On days 60 through 380 every 40 days, require an origin no older than three days and three elements within the preceding 14 days including origin. Predict at the epoch nearest 30 days within one day. Use a common TEME epoch for both vectors. Require immediate element availability as an approximation. Record absent histories, unavailable SGP4 forecasts, missing labels and method fallbacks. Pool each group separately and retain all windows. Primary outcomes are adaptive minus raw median position discrepancy and frozen minus constant 0.90 quantile loss. Show empirical coverage, median radius, 90th percentile discrepancy, large regressions and paired results. Include history-only, B-star-only and altitude-only error radius controls. Monitor conditional coverage by window. Repeated IDs are not independent.

For the ranking replay, calculate all ranks at exactly origin + 30 days before looking up outcomes. Include unmatched histories, count invalid forecasts separately and budget ceil(10% of successfully issued forecasts) per window. Compare highest frozen radius, history-only radius, absolute B-star and lowest altitude. For identical scores use ascending catalogue ID string. Measure capture of the highest ceil(10% of observed discrepancies) by window, selected but unknown outcomes and expected hits under random selection. This task prioritizes review of catalogue discrepancy, not collision probability. Freeze any additional combination separately after H07 before opening DMSP outcomes.


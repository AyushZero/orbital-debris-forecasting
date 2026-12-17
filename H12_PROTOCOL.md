# H12 validation on unused launch groups

Freeze candidate groups by local SATCAT launch and exact debris name, and by the documented breakup association below. Launch membership is a catalogue proxy for event association. All IDs from the original rolling-study features and confirmation membership are excluded. The four candidates include a near-circular group and three groups with historically eccentric parent orbits. The archive samples mature tracked debris.

| Launch | Exact SATCAT name | Breakup source |
|---|---|---|
| 1991-056 | SL-14 DEB | [NASA breakup history, 1991-056B](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=61) |
| 2018-079 | ATLAS 5 CENTAUR DEB | [NASA breakup history, 2018-079B](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=60) |
| 2006-006 | BREEZE-M DEB | [NASA breakup history, 2006-006B](https://www.orbitaldebris.jsc.nasa.gov/library/HOOSF_16e.pdf#page=500) |
| 2008-011 | BREEZE-M DEB | [NASA breakup report, 2008-011B](https://orbitaldebris.jsc.nasa.gov/newsletter/pdfs/ODQNv16i4.pdf#page=2) |

Reuse the calendar study’s days 40–320, 40-day intervals, 3-day origin age, three records within 14 days, and nearest 30 ± 1 day label. Keep first valid ID–epoch pair and apply decay and checksum checks. Eligibility requires at least 30 timing-matched IDs and four windows with at least ten timing matches in each year. Use all passing groups. Report failed candidates and unmatched histories without substitution. Eligibility uses timestamps and fields only.

Use the frozen enhanced, history and absolute B-star models with their original calibration. Include the original global constant, a group constant from 2024, and the enhanced radius multiplied by the 2024 within-group 90% error-to-radius order statistic. Use the existing finite-sample convention and a five-day gap to the first 2025 scored origin. Save these parameters before 2025 forecasts are scored. No model fitting. Compare 2025 mean 0.90 quantile loss of adjusted versus frozen enhanced and group constant as the main outcomes. Report empirical coverage, window minima, median radius, raw error 90th percentile, and scope by prior ID membership, eccentricity above the original calibration maximum of 0.04302, and perigee below 450 km. Empty strata carry no estimate. Report group results independently.

The forecast is evaluated at the matched reference epoch. TLE publication time is approximated by epoch. The cohorts are independent of previous model development by launch and ID, with possible repeated observations across windows and years within each group. These windows measure catalogue discrepancy. No independent physical tracking data are used.


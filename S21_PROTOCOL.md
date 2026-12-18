# S21 | Robustness of historical drag estimation

Freeze before running. Keep the S20 coupled, wide and selected fits and their phase guards, priors, bounds, persistence and selection rule unchanged. No optimization, new labels, training, or S15 exclusion changes. Use synthetic cases and the existing S19–20 diagnostic rows only. This is a deterministic stress grid, not a population sample.

Use S20's 12 combinations of perigee (350, 550, 800 km) and physical drag multiplier (0.5, 1, 2, 4), 200 km apogee increment and common March 2009 epoch. Generate histories backwards daily for ten days with the same 60 s solver. Keep the terminal truth unperturbed. Compare 14 paired conditions per combination.

- Clean nominal case. Verify all three fits against S20 zero perturbation.
- Density times 0.5 or 2 throughout, and the same two histories with density returning to nominal immediately after the cutoff.
- Solar pressure times 0.5 or 2 throughout at fixed drag.
- Irregular days 0, 2, 5, 6, 10 and sparse days 0, 6, 10 from the same daily history.
- Four endpoint noise draws with independent Gaussian longitude displacement and semilatus rectum SDs 1 km and 20 m. Use NumPy default_rng with SeedSequence [2121, perigee, twice physical multiplier, draw index 0–3].
- Combined double historical density returning to nominal, double solar pressure, irregular cadence and the first noise draw.

Lock fit choices before forecast scoring. Verify equivalent drag-density products and identical history pairs for density reversion. Report absolute multiplier errors relative to both physical drag and historical effective product. These forces are manipulated separately. A density multiplier and drag multiplier with identical product cannot be distinguished from these orbits alone.

Forecast from measured endpoints at 7 and 30 days. Use 30 s forward truth, completed-day persistence with the specified perturbation, and unmodified 60 s forecasts. Truth exits have undefined distances for all methods. Tabulate those cases and predicted exits separately. Retain 20,000 km for each forecast exit with valid truth. Report identical truth support across methods, median, mean, p90, worst case, failure counts, rejections and paired wins. No confidence claims from replicated deterministic settings.

Primary stress comparison is wide versus coupled day-30 median across all perturbed cases with valid truth. Also assess selected. For a frozen transfer proposal require lower pooled median, no higher pooled mean, p90 or exit count at both horizons, and no higher day-30 p90 or exit count separately for persistent density, reverted density, solar, irregular, sparse, noise and combined conditions. A pass only warrants protocol and leakage review. Otherwise prioritize uncertainty-aware physical initialization before encoder integration. Avoid promoting on synthetic results.

Inspect 34105 and the five S19 extremes with existing prefix decisions and day-30 distances. Compare rejected starts, bounds and short versus long ranking, retaining guarded S13. No tuning on these cases.

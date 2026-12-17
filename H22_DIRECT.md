# H22 secondary comparison

The initial development results suggested the direct learner could improve pinball loss,
while guard ablations raised doubts about incremental history information. Before evaluating
shifted scores, compare direct 90th quantile radii with no blend. Refit all five dense modes
and the same full learner on eight 40-day-spaced training cutoffs. Include a floor at 95%
of fixed and a reinforced variant multiplying the standalone learner by the square root
of the shock multiplier. Retain both losses and coverage for all methods. These models
reuse 2024 launches and 2025 weather. Report the original guard comparison separately.

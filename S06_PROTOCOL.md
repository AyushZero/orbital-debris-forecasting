# S06 | Local closest approach under controlled geometry

A deterministic propagation and geometry unit benchmark only. The catalogue experiment cannot supply calibrated encounter states. Do not use catalogue predictions to infer collisions.

Use independent 500 km circular two-body orbits under the existing zero-perturbation Hybrid configuration. Construct a known simultaneous positive x-axis crossing at 103.25 s with radial offsets 0.1, 1 and 10 m, inclinations differing by 0.1, 30 and 90 degrees. For any two points on concentric spheres, distance is at least the difference in radii. At this crossing the two positions saturate the bound. Use spheres of radii 0.2 and 0.3 m only as an illustrative geometric threshold.

Within a 240 s window use 60 s screening samples and refine a negative-to-positive root of relative position dotted with relative velocity using propagated states. Include both endpoints. Test a crossing before and after the window. Require time error below 0.0001 s and range error below 0.001 m at interior minima. Count threshold outcomes before and after refinement. No random sampling or encounter probability. Bracketing is local and can miss multiple stationary points in one interval. Do not extrapolate to arbitrary catalogue screening.

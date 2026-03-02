# Current Focus

## Active Milestone
Set up implementation-ready baseline context for first code scaffold of the steady foiling VPP.

## Immediate Priorities
1. Calibrate newly integrated real aero/foil data paths for stable convergence.
2. Improve nested-trim sweep convergence on the v1 grid.
3. Reduce v1 grid runtime to the <= 2 minute target.

## Risks
- Missing/uncertain dataset sources for aero and foil viscous corrections.
- Mode transition discontinuities may hurt solver robustness.
- Naming inconsistency in existing files may leak into package naming.
- Placeholder force/data models currently limit grid-wide convergence.
- Current pass rate and runtime remain below target.

## TODO
- TODO: Reconcile benchmark definition with current real-data-integrated model path (`benchmarks/v1_equilibrium_baseline.json` is stale vs current solver behavior).
- TODO: Define and implement a runtime config switch between `fallback`, `blended`, and `real-only` aero/foil data modes for reproducible verification runs.
- TODO: Externalize solver/optimization tuning constants (objective penalties, blend ratios, calibration scales) into a documented config contract.

## Resolved Items
- Package naming decision: use `glyndwr_yacht` as canonical Python package name in repository `Glyndwr-Yacht`.
- First solver backend: `scipy.optimize.root(method="hybr")` with local damped-Newton fallback.
- Initial variable bounds:
  - `V_ms`: `[0.1, 20.0]`
  - `leeway_rad`: `[-0.35, 0.35]`
  - `heel_rad`: `[-0.70, 0.70]`
  - `pitch_rad`: `[-0.50, 0.50]`
  - `sink_m`: `[0.0, 0.5]`
  - `ride_m`: `[0.0, 2.0]`
- First benchmark scenario for the verification harness:
  - Wind cell: `TWS = 6 kn`, `TWA = 90 deg`
  - Nested trim optimization enabled in v1
  - Expected values defined in `docs/context/verification.md`

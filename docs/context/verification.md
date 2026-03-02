# Verification

Use these checks to validate implementation correctness.

## Numerical Convergence Gates
- Equilibrium residual norm must be below configured tolerance.
- Solver must report convergence status and iteration count.
- Failed cells must be recorded with reason code.
- Baseline tolerances:
  - Residual 2-norm: `||R||_2 <= 1e-4`
  - Per-axis force residual magnitude: `<= 1.0 N`
  - Per-axis moment residual magnitude: `<= 0.5 N*m`

## Physics Sanity Gates
- Vertical balance consistency:
  - In full foiling candidates, foil vertical support should match weight within tolerance.
- Sign checks:
  - Drag components oppose relative flow.
  - Restoring moments have expected sign near trim perturbations.
- Bounds checks:
  - No solution may exceed configured control or heel/pitch bounds.

## Regression Gates
- Fixed benchmark wind cells must reproduce:
  - boat speed within tolerance band
  - key force components within tolerance band
- Output schema stability:
  - polar export columns remain backward-compatible unless version-bumped.
- Sweep pass-rate requirement:
  - At least `95%` of cells in the configured sweep must converge.
  - Note: placeholder data/model fidelity is expected to underperform this gate until calibrated sources are integrated.

## Current Baseline Status
- Sweep runner: `scripts/run_v1_sweep.py`
- Grid: `TWS [4, 6, 8, 10] kn` x `TWA [45, 60, 75, 90, 120, 150] deg`
- Latest measured status with nested trim optimization:
  - total cells: `24`
  - converged cells: `9`
  - pass rate: `37.50%`
  - runtime: `139.82 s`
  - Runtime target (`<= 120 s`) is not yet met.
  - Pass-rate target (`>= 95%`) is not yet met.

## Baseline Benchmark Definition
- Initial benchmark cells:
  - Cell A: `TWS = 6 kn`, `TWA = 90 deg`
- Expected values:
  - Stored in `benchmarks/v1_equilibrium_baseline.json`.
  - Tolerance bands:
    - `boat_speed_ms`: `+-0.05`
    - each force component: `+-2.0 N`
    - each moment component: `+-1.0 N*m`
- TODO: Regenerate and version benchmark baseline after real-data integration so benchmark file matches current model behavior.
- TODO: Record benchmark run mode (`fallback`/`blended`/`real`) in benchmark artifacts to prevent cross-mode regressions.

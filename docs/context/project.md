# Project Context

## Goal
Create a practical Python VPP for a foiling RC yacht that can evaluate many design candidates and wind conditions on a household computer.

## Scope In
- Steady/quasi-static equilibrium solves per wind cell.
- 6-DOF force and moment balance residual formulation.
- Modular force model:
  - Aerodynamic sail forces
  - Hydrofoil forces (LLM/VLM + viscous corrections)
  - Hull resistance and buoyancy in non-full-foiling modes
- Trim/control variables in optimization loop.

## Scope Out (For Initial Build)
- Full time-domain dynamic simulation.
- CFD-in-the-loop workflows.
- High-fidelity unsteady ventilation/crash modeling.

## Success Criteria
- Produce stable polar outputs across selected TWS/TWA grid.
- Solve force/moment equilibrium with defined residual tolerance.
- Enable parameter sweeps over foil geometry and control settings.
- Keep runtime practical for iterative design exploration.

## Resolved Baseline Targets
- First target wind grid (v1 debug baseline):
  - `TWS_kn = [4, 6, 8, 10]`
  - `TWA_deg = [45, 60, 75, 90, 120, 150]`
- First optimization objective:
  - Maximize boat speed per wind cell.
  - v1 uses nested trim optimization around equilibrium solves.
- Minimum acceptable runtime target:
  - `<= 2 minutes` for one full v1 debug-grid sweep on household CPU.

# Interfaces

This file defines implementation contracts between modules.

## Global Rules
- Units must be SI.
- Forces in Newtons, moments in N*m.
- Angles in radians internally.
- Each module must declare reference point/frame for moments.

## Module Contracts

### `environment`
- Inputs: config values (rho_air, rho_water, nu_air, nu_water, g).
- Outputs: immutable environment state object.

### `geometry`
- Inputs: hull params, foil params, rig params, mass properties.
- Outputs: geometric entities and reference points used by all force modules.

### `aero`
- Inputs: apparent wind state, sail trim state, rig geometry, aero coeff data.
- Outputs:
  - `F_aero_body: (3,)`
  - `M_aero_body_about_ref: (3,)`
  - metadata (selected sail set, depower state)

### `hydro`
- Inputs: boat state, water-relative inflow, foil geometry, hull geometry, hydro data.
- Outputs:
  - `F_hydro_body: (3,)`
  - `M_hydro_body_about_ref: (3,)`
  - mode metadata (displacement/semi/full-foiling indicators)

### `equilibrium`
- Inputs: candidate state/trim vector `x`, force modules, constraints.
- Outputs:
  - residual vector `R(x): (6,)`
  - solver diagnostics (iterations, convergence flags)

### `trim_optimization`
- Inputs: wind cell, design params, bounds/constraints, equilibrium solver.
- Outputs:
  - `TrimOptimizationResult` including:
    - best trim vector
    - equilibrium result at best trim
    - objective value (maximize boat speed with penalties)
    - evaluation count

### `postprocess`
- Inputs: solved cells and diagnostics.
- Outputs: polar tables, summary metrics, failure maps.

## Resolved Contracts
- State vector ordering for equilibrium state `x_state`:
  - `[V_ms, leeway_rad, heel_rad, pitch_rad, sink_m, ride_m]`
- Trim controls are separated as `x_trim` (nested-trim optimization active in current baseline):
  - `rudder_rad`
  - `elevator_rad`
  - `sail_flat`
  - `crew_offset_y_m`
- Canonical schema names (dataclass-based in v1):
  - `EnvironmentConfig`
  - `MassProperties`
  - `BoatGeometry`
  - `WindCell`
  - `StateVector`
  - `TrimVector`
  - `ForceMoment`
  - `ConstraintViolation`
  - `ConstraintReport`
  - `EquilibriumResult`
- Constraint reporting contract:
  - Use structured violations (`ConstraintReport`) as the default interface.
  - No exception-driven flow in baseline sweep execution.
- TODO: Define canonical runtime model-config schema for calibration/blending/tuning constants currently hardcoded in force and optimization modules.

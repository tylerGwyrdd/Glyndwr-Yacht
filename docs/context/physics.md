# Physics Context

## Frame And Sign Conventions
- Body frame:
  - `x`: forward
  - `y`: starboard
  - `z`: downward
- Equilibrium is solved in body-frame components.

## Governing Equilibrium
Solve steady-state residuals:
- `sum(Fx) = 0`
- `sum(Fy) = 0`
- `sum(Fz) = 0`
- `sum(Mx) = 0`
- `sum(My) = 0`
- `sum(Mz) = 0`

## Core Force Groups
- Aero: sail lift/drag and windage resolved into body-axis forces/moments.
- Hydrofoils: lift/drag/moments from lifting-surface model with viscous drag augmentation.
- Hull: buoyancy + resistance where wetted.
- Gravity: weight at CG.

## Mode Logic
- Displacement/semi-foiling: hull buoyancy and hull resistance active.
- Full foiling: hull buoyancy near zero, foil vertical force balances weight.
- v1 transition policy: hard switching with hysteresis.
  - Enter full-foiling mode when `foil_vertical_support_ratio >= 0.98`.
  - Exit full-foiling mode when `foil_vertical_support_ratio <= 0.92`.

## Modeling Assumptions
- Steady flat-water conditions for baseline VPP.
- Quasi-steady force models.
- Foils mostly in attached-flow operating envelope.
- Free-surface effects handled via engineering correction (not CFD).

## Resolved Modeling Details
- Yaw equilibrium policy: always enforce `sum(Mz) = 0` in v1.
- Free-surface correction method: simple depth-based scalar correction for foil lift and induced effects.
  - Correction factor form: `k_fs = clamp(h_over_c / 2.0, 0.60, 1.00)`, where `h_over_c = submergence_depth / reference_chord`.
  - Applicability bounds for v1 correction:
    - Recommended when `0.2 <= h_over_c <= 2.0`.
    - Outside bounds, correction is clamped and a constraint warning should be emitted.
- Stall policy:
  - Soft penalty starts at `|CL| >= 0.90 * CL_max`.
  - Hard cap at `|CL| = CL_max`.

# Modeling Decisions

Use this file for architecture/physics decisions that affect implementation behavior.

## Accepted

### DEC-001: Baseline Solver Type
- Decision: Use steady 6-DOF quasi-static equilibrium VPP as baseline.
- Why: Best tradeoff between physical consistency and sweep runtime.
- Implication: Dynamic stability is out-of-scope for baseline.

### DEC-002: Foil Force Model
- Decision: Use lifting-line or VLM-style inviscid model plus viscous polar corrections.
- Why: Captures induced effects with practical runtime.
- Implication: Requires external or generated section polar datasets.

### DEC-003: Architecture Pattern
- Decision: Modular force build-up with explicit force/moment contribution per module.
- Why: Improves testability and solver transparency.
- Implication: Strict module I/O contracts are required.

### DEC-004: Package Naming
- Decision: Use `glyndwr_yacht` as canonical Python package name.
- Why: Matches repository identity while staying Python-package compliant.
- Implication: All module imports and docs examples use `glyndwr_yacht.*`.

### DEC-005: State/Trim Separation
- Decision: Keep equilibrium state variables and trim controls in separate vectors.
- Why: Clarifies solver contracts and simplifies future transition to trim optimization.
- Implication: `x_state` solved by equilibrium module; `x_trim` managed externally.

## Resolved In Current Baseline

### DEC-P001: Nonlinear Solver Backend
- Options: `scipy.optimize.root` vs custom damped Newton.
- Decision: Primary `scipy.optimize.root(method="hybr")`; fallback local damped Newton.
- Why: Fast path to robust baseline with known solver behavior.
- Implication: SciPy is required for preferred solve path; local fallback preserves operability.

### DEC-P002: Optimization Strategy
- Options: nested trim optimization vs constrained NLP.
- Decision: v1 now uses nested trim optimization around the equilibrium solve.
- Why: Improves solve feasibility over fixed-trim while keeping implementation/simple debugging manageable.
- Implication: Constrained NLP is deferred.
- Upgrade trigger:
  - Move to constrained NLP after calibrated datasets are integrated and nested strategy plateaus below pass-rate/runtime targets.

### DEC-P003: Mode Transition Handling
- Options: hard switching vs smoothed blending between displacement/semi/full-foiling.
- Decision: Hard switching with hysteresis.
- Why: Maintains mode clarity while reducing mode-chatter near thresholds.
- Implication: Transition thresholds must be documented and deterministic.

### DEC-006: Yaw Equation Policy
- Decision: Always enforce `Mz = 0` in the equilibrium residual.
- Why: Preserves full 6-DOF force/moment consistency.
- Implication: No heading simplification in v1 residual formulation.

### DEC-007: Stall Handling
- Decision: Soft penalty near limits with hard absolute caps.
- Why: Improves numerical behavior without permitting nonphysical extremes.
- Implication: Constraint layer provides both continuous penalties and explicit violations.

### DEC-008: Free-Surface Correction
- Decision: Use a simple depth-based scalar correction in v1.
- Why: Lower implementation complexity for scaffold while retaining first-order effect.
- Implication: Applicability bounds must be explicit; upgrade path to mirror-foil method remains open.

### DEC-009: Imported Polar Calibration Factor
- Decision: Apply interim scaling `cd_profile_effective = max(0.0015, 0.35 * cd_profile_raw)` when using imported NACA0012 polar dataset.
- Why: Keeps equilibrium solver operable while using a first real dataset that is not yet waterfoil-calibrated for final use.
- Implication: This factor must be replaced once waterfoil-specific calibrated drag data is integrated.

### DEC-010: Real Aero Table With Trim Mapping
- Decision: Use imported real aerodynamic coefficient table (`Cl`, `Cd` vs AWA) as baseline and map depower (`sail_flat`) via scalar modifiers.
- Why: Enables traceable real-source aerodynamic input while preserving v1 control variable behavior with limited source coverage.
- Implication: Current aero table reflects a single sail-angle curve-fit source; full sail-set calibration is still required for final baseline fidelity.

### DEC-011: Imported Aero Curve Interim Calibration
- Decision: Apply interim baseline scaling for imported aero curve data and blend with fallback model:
  - `cl_base = 0.85 * cl_raw`
  - `cd_base = max(0.01, 0.08 * cd_raw)`
  - blended coefficients in runtime: `10%` real-table path + `90%` fallback path.
- Why: Maintains numerical operability with current placeholder hydro/hull model while preserving source-traceable aero input structure.
- Implication: Blending/scaling must be replaced by calibrated sail-set-specific aerodynamic data in final baseline.
- TODO: Promote interim blend/scaling constants into a versioned calibration set with documented provenance and validity range.
- TODO: Add decision on whether default runtime mode should be `fallback` or `blended` until full calibration datasets are available.

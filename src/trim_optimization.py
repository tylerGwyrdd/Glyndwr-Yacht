from __future__ import annotations

from dataclasses import replace
from typing import Dict, Tuple

import numpy as np

from .equilibrium import solve_equilibrium
from .types import EquilibriumResult, StateVector, TrimOptimizationResult, TrimVector, WindCell

TRIM_BOUNDS = {
    "rudder_rad": (-0.35, 0.35),
    "elevator_rad": (-0.35, 0.35),
    "sail_flat": (0.0, 1.0),
    "crew_offset_y_m": (-0.25, 0.25),
}


def _clip_trim(trim: TrimVector) -> TrimVector:
    clipped = {}
    for key, (lower, upper) in TRIM_BOUNDS.items():
        clipped[key] = float(np.clip(getattr(trim, key), lower, upper))
    return TrimVector(**clipped)


def _objective(result: EquilibriumResult) -> float:
    residual_norm = float(np.linalg.norm(result.residual))
    penalty = 80.0 * residual_norm
    if not result.converged:
        penalty += 300.0
    if result.constraints.has_hard_violation:
        penalty += 5_000.0
    return -result.state.V_ms + penalty


def optimize_trim_for_wind_cell(
    wind_cell: WindCell,
    initial_trim: TrimVector | None = None,
    initial_state: StateVector | None = None,
    max_iterations: int = 12,
) -> TrimOptimizationResult:
    trim = _clip_trim(initial_trim or TrimVector())
    step: Dict[str, float] = {
        "rudder_rad": 0.04,
        "elevator_rad": 0.06,
        "sail_flat": 0.08,
        "crew_offset_y_m": 0.04,
    }
    min_step = {
        "rudder_rad": 0.004,
        "elevator_rad": 0.004,
        "sail_flat": 0.01,
        "crew_offset_y_m": 0.005,
    }

    cache: Dict[Tuple[float, float, float, float], EquilibriumResult] = {}
    evaluations = 0
    warm_state = initial_state

    def evaluate(t: TrimVector) -> EquilibriumResult:
        nonlocal evaluations, warm_state
        t = _clip_trim(t)
        key = (
            round(t.rudder_rad, 5),
            round(t.elevator_rad, 5),
            round(t.sail_flat, 5),
            round(t.crew_offset_y_m, 5),
        )
        if key not in cache:
            result = solve_equilibrium(wind_cell=wind_cell, trim=t, initial_state=warm_state)
            cache[key] = result
            evaluations += 1
        result = cache[key]
        warm_state = result.state
        return result

    best_result = evaluate(trim)
    best_obj = _objective(best_result)

    keys = ["rudder_rad", "elevator_rad", "sail_flat", "crew_offset_y_m"]
    for _ in range(max_iterations):
        improved = False
        for key in keys:
            current = getattr(trim, key)
            candidates = [current - step[key], current, current + step[key]]
            candidate_pairs = []
            for value in candidates:
                lower, upper = TRIM_BOUNDS[key]
                candidate_trim = replace(trim, **{key: float(np.clip(value, lower, upper))})
                result = evaluate(candidate_trim)
                candidate_pairs.append((candidate_trim, result, _objective(result)))
            candidate_pairs.sort(key=lambda item: item[2])
            best_candidate_trim, best_candidate_result, best_candidate_obj = candidate_pairs[0]
            if best_candidate_obj + 1e-9 < best_obj:
                trim = best_candidate_trim
                best_result = best_candidate_result
                best_obj = best_candidate_obj
                improved = True
        if not improved:
            for key in keys:
                step[key] *= 0.5
            if all(step[key] <= min_step[key] for key in keys):
                break

    # Final refinement at the selected trim using the best known state as warm-start.
    refined_result = solve_equilibrium(wind_cell=wind_cell, trim=trim, initial_state=best_result.state)
    evaluations += 1
    refined_obj = _objective(refined_result)
    if refined_obj < best_obj:
        best_result = refined_result
        best_obj = refined_obj

    return TrimOptimizationResult(
        wind_cell=wind_cell,
        best_trim=trim,
        equilibrium=best_result,
        objective_value=best_obj,
        evaluations=evaluations,
        converged=best_result.converged,
    )


def solve_cell_fixed_trim(wind_cell: WindCell, trim: TrimVector | None = None) -> EquilibriumResult:
    """v1 scaffold path: fixed trim controls, no optimizer."""
    return solve_equilibrium(wind_cell=wind_cell, trim=trim or TrimVector())

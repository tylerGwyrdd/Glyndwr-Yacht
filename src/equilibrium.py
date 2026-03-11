from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from .aero import compute_aero_force_moment
from .constraints import STATE_BOUNDS, evaluate_constraints
from .environment import make_environment
from .geometry import make_geometry, make_mass_properties
from .hydro import CL_MAX, compute_hydro_force_moment
from .types import EquilibriumResult, ForceMoment, StateVector, TrimVector, WindCell

try:
    from scipy.optimize import root as scipy_root
except Exception:  # pragma: no cover - fallback path when scipy is unavailable
    scipy_root = None


@dataclass
class _SolveContext:
    last_mode: str = "displacement"
    last_breakdown: dict[str, ForceMoment] | None = None
    last_constraints_penalty: float = 0.0


def _finite_difference_jacobian(f: Callable[[np.ndarray], np.ndarray], x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    f0 = f(x)
    j = np.zeros((f0.size, x.size), dtype=float)
    for i in range(x.size):
        x_perturbed = x.copy()
        x_perturbed[i] += eps
        j[:, i] = (f(x_perturbed) - f0) / eps
    return j


def _damped_newton(
    f: Callable[[np.ndarray], np.ndarray], x0: np.ndarray, max_iter: int = 60, tol: float = 1e-4
) -> tuple[np.ndarray, bool, int]:
    x = x0.copy().astype(float)
    lower = np.array([STATE_BOUNDS[k][0] for k in ("V_ms", "leeway_rad", "heel_rad", "pitch_rad", "sink_m", "ride_m")], dtype=float)
    upper = np.array([STATE_BOUNDS[k][1] for k in ("V_ms", "leeway_rad", "heel_rad", "pitch_rad", "sink_m", "ride_m")], dtype=float)
    for k in range(1, max_iter + 1):
        x = np.clip(x, lower, upper)
        r = f(x)
        r_norm = np.linalg.norm(r)
        if r_norm <= tol:
            return x, True, k

        j = _finite_difference_jacobian(f, x)
        jt = j.T
        lambda_diag = 1e-3
        a = jt @ j + lambda_diag * np.eye(x.size)
        g = jt @ r
        try:
            dx = np.linalg.solve(a, -g)
        except np.linalg.LinAlgError:
            dx = -0.05 * g

        alpha = 1.0
        accepted = False
        for _ in range(12):
            candidate = np.clip(x + alpha * dx, lower, upper)
            if np.linalg.norm(f(candidate)) < r_norm:
                x = candidate
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            x = x + 0.1 * dx
    return x, False, max_iter


def solve_equilibrium(
    wind_cell: WindCell,
    trim: TrimVector | None = None,
    initial_state: StateVector | None = None,
) -> EquilibriumResult:
    env = make_environment()
    geometry = make_geometry()
    mass = make_mass_properties()
    trim = trim or TrimVector()
    initial_state = initial_state or StateVector(V_ms=2.0, leeway_rad=0.04, heel_rad=0.10, pitch_rad=0.03, sink_m=0.08, ride_m=0.25)

    ctx = _SolveContext()
    weight = np.array([0.0, 0.0, mass.mass_kg * env.g], dtype=float)
    lower = np.array([STATE_BOUNDS[k][0] for k in ("V_ms", "leeway_rad", "heel_rad", "pitch_rad", "sink_m", "ride_m")], dtype=float)
    upper = np.array([STATE_BOUNDS[k][1] for k in ("V_ms", "leeway_rad", "heel_rad", "pitch_rad", "sink_m", "ride_m")], dtype=float)

    def residual(x: np.ndarray) -> np.ndarray:
        x_clamped = np.clip(x, lower, upper)
        if not np.all(np.isfinite(x_clamped)):
            return np.full(6, 1e6, dtype=float)
        state = StateVector.from_array(x_clamped)
        aero = compute_aero_force_moment(env, geometry, wind_cell, trim)
        hydro, mode = compute_hydro_force_moment(
            env,
            geometry,
            mass,
            state,
            trim,
            twa_rad=wind_cell.twa_rad,
            last_mode=ctx.last_mode,
        )
        ctx.last_mode = mode

        constraints = evaluate_constraints(state, cl_nominal=hydro.metadata["cl_nominal"], cl_max=CL_MAX)
        ctx.last_constraints_penalty = constraints.soft_penalty

        total_force = aero.F_body + hydro.F_body + weight
        total_moment = aero.M_body + hydro.M_body
        result = np.concatenate([total_force, total_moment], axis=0)
        if not np.all(np.isfinite(result)):
            return np.full(6, 1e6, dtype=float)

        if constraints.soft_penalty > 0.0:
            result = result + constraints.soft_penalty * np.array([0.0, 0.0, 0.01, 0.01, 0.01, 0.0], dtype=float)

        ctx.last_breakdown = {
            "aero": aero,
            "hydro": hydro,
            "gravity": ForceMoment(F_body=weight.copy(), M_body=np.zeros(3, dtype=float), metadata={"weight_n": weight[2]}),
        }
        return result

    x0 = initial_state.as_array()
    method_used = "damped_newton"

    if scipy_root is not None:
        scipy_result = scipy_root(residual, x0, method="hybr")
        x = scipy_result.x
        converged = bool(scipy_result.success and np.linalg.norm(residual(x)) <= 1e-4)
        iterations = int(scipy_result.nfev)
        method_used = "scipy_root_hybr"
        if not converged:
            x_start = np.clip(x, lower, upper)
            x, converged, iterations_fallback = _damped_newton(residual, x_start)
            iterations += iterations_fallback
            method_used = "scipy_root_hybr->damped_newton"
    else:
        x, converged, iterations = _damped_newton(residual, x0)

    x = np.clip(x, lower, upper)
    state = StateVector.from_array(x)
    breakdown = ctx.last_breakdown if ctx.last_breakdown is not None else {}
    hydro_meta = breakdown.get("hydro", ForceMoment(np.zeros(3), np.zeros(3), {})).metadata if breakdown else {}
    constraints = evaluate_constraints(state, cl_nominal=float(hydro_meta.get("cl_nominal", 0.0)), cl_max=CL_MAX)

    return EquilibriumResult(
        state=state,
        trim=trim,
        residual=residual(x),
        converged=converged and (not constraints.has_hard_violation),
        iterations=iterations,
        method_used=method_used,
        mode=ctx.last_mode,
        force_breakdown=breakdown,
        constraints=constraints,
    )

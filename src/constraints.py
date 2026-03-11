from __future__ import annotations

from .types import ConstraintReport, ConstraintViolation, StateVector


STATE_BOUNDS = {
    "V_ms": (0.1, 20.0),
    "leeway_rad": (-0.35, 0.35),
    "heel_rad": (-0.70, 0.70),
    "pitch_rad": (-0.50, 0.50),
    "sink_m": (0.0, 0.5),
    "ride_m": (0.0, 2.0),
}


def evaluate_constraints(state: StateVector, cl_nominal: float, cl_max: float) -> ConstraintReport:
    violations: list[ConstraintViolation] = []
    soft_penalty = 0.0

    for key, (lower, upper) in STATE_BOUNDS.items():
        value = float(getattr(state, key))
        if value < lower:
            violations.append(
                ConstraintViolation(
                    code=f"{key}_LOW",
                    message=f"{key} below lower bound",
                    value=value,
                    limit=lower,
                    hard=True,
                )
            )
        if value > upper:
            violations.append(
                ConstraintViolation(
                    code=f"{key}_HIGH",
                    message=f"{key} above upper bound",
                    value=value,
                    limit=upper,
                    hard=True,
                )
            )

    soft_start = 0.90 * cl_max
    abs_cl = abs(cl_nominal)
    if abs_cl > soft_start:
        delta = abs_cl - soft_start
        soft_penalty += 25.0 * delta * delta
        violations.append(
            ConstraintViolation(
                code="CL_SOFT",
                message="Section CL entered soft penalty band",
                value=abs_cl,
                limit=soft_start,
                hard=False,
            )
        )
    if abs_cl > cl_max:
        violations.append(
            ConstraintViolation(
                code="CL_HARD",
                message="Section CL exceeded hard cap",
                value=abs_cl,
                limit=cl_max,
                hard=True,
            )
        )

    return ConstraintReport(violations=violations, soft_penalty=soft_penalty)

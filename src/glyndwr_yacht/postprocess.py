from __future__ import annotations

from typing import Iterable, List

from .types import EquilibriumResult


def to_polar_rows(results: Iterable[EquilibriumResult], tws_kn: float, twa_values_deg: List[float]) -> list[dict]:
    rows = []
    for result, twa in zip(results, twa_values_deg):
        rows.append(
            {
                "tws_kn": tws_kn,
                "twa_deg": twa,
                "boat_speed_ms": result.state.V_ms,
                "leeway_rad": result.state.leeway_rad,
                "heel_rad": result.state.heel_rad,
                "pitch_rad": result.state.pitch_rad,
                "mode": result.mode,
                "converged": result.converged,
            }
        )
    return rows

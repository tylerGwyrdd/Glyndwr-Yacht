from __future__ import annotations

import csv
import json
import time
from pathlib import Path

from glyndwr_yacht.trim_optimization import optimize_trim_for_wind_cell
from glyndwr_yacht.types import WindCell

TWS_GRID_KN = [4, 6, 8, 10]
TWA_GRID_DEG = [45, 60, 75, 90, 120, 150]
OPT_MAX_ITER = 10


def _row_from_result(tws: float, twa: float, result):
    eq = result.equilibrium
    return {
        "tws_kn": tws,
        "twa_deg": twa,
        "converged": eq.converged,
        "mode": eq.mode,
        "method_used": eq.method_used,
        "evaluations": result.evaluations,
        "objective": result.objective_value,
        "residual_norm": float((eq.residual**2).sum() ** 0.5),
        "V_ms": eq.state.V_ms,
        "leeway_rad": eq.state.leeway_rad,
        "heel_rad": eq.state.heel_rad,
        "pitch_rad": eq.state.pitch_rad,
        "sink_m": eq.state.sink_m,
        "ride_m": eq.state.ride_m,
        "rudder_rad": result.best_trim.rudder_rad,
        "elevator_rad": result.best_trim.elevator_rad,
        "sail_flat": result.best_trim.sail_flat,
        "crew_offset_y_m": result.best_trim.crew_offset_y_m,
    }


def main() -> None:
    start = time.perf_counter()
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    total = 0
    converged = 0

    for tws in TWS_GRID_KN:
        for twa in TWA_GRID_DEG:
            total += 1
            result = optimize_trim_for_wind_cell(
                WindCell(tws_kn=tws, twa_deg=twa),
                max_iterations=OPT_MAX_ITER,
            )
            rows.append(_row_from_result(tws, twa, result))
            if result.converged:
                converged += 1

    runtime_s = time.perf_counter() - start
    pass_rate = converged / max(total, 1)

    csv_path = out_dir / "v1_sweep_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "total_cells": total,
        "converged_cells": converged,
        "pass_rate": pass_rate,
        "runtime_s": runtime_s,
        "runtime_target_s": 120.0,
        "meets_runtime_target": runtime_s <= 120.0,
        "meets_pass_rate_target": pass_rate >= 0.95,
        "grid": {"tws_kn": TWS_GRID_KN, "twa_deg": TWA_GRID_DEG},
        "results_csv": str(csv_path),
    }
    summary_path = out_dir / "v1_sweep_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

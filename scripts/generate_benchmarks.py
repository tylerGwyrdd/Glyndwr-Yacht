from __future__ import annotations

import json
from pathlib import Path

from glyndwr_yacht.equilibrium import solve_equilibrium
from glyndwr_yacht.types import WindCell


def _result_to_record(result):
    return {
        "boat_speed_ms": result.state.V_ms,
        "leeway_rad": result.state.leeway_rad,
        "heel_rad": result.state.heel_rad,
        "pitch_rad": result.state.pitch_rad,
        "sink_m": result.state.sink_m,
        "ride_m": result.state.ride_m,
        "residual_norm": float((result.residual**2).sum() ** 0.5),
        "mode": result.mode,
        "converged": result.converged,
        "method_used": result.method_used,
        "force_total_N": [float(x) for x in result.residual[:3]],
        "moment_total_Nm": [float(x) for x in result.residual[3:]],
    }


def main() -> None:
    benchmarks = {
        "cell_A_tws6_twa90": _result_to_record(solve_equilibrium(WindCell(tws_kn=6.0, twa_deg=90.0))),
    }

    out_path = Path("benchmarks/v1_equilibrium_baseline.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(benchmarks, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

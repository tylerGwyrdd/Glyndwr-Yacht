from __future__ import annotations

import numpy as np

from .aero_data import lookup_cl_cd
from .types import BoatGeometry, EnvironmentConfig, ForceMoment, TrimVector, WindCell


def compute_aero_force_moment(
    env: EnvironmentConfig,
    geometry: BoatGeometry,
    wind: WindCell,
    trim: TrimVector,
) -> ForceMoment:
    q_air = 0.5 * env.rho_air * wind.tws_ms**2
    twa_offset = abs(wind.twa_rad - (np.pi / 2.0))
    cl_fallback = max(0.15, 0.95 - 0.28 * twa_offset)
    cd_fallback = 0.14 + 0.10 * (trim.sail_flat**2)
    table_lookup = lookup_cl_cd(abs(wind.twa_rad))
    if table_lookup is not None:
        cl_base_raw, cd_base_raw = table_lookup
        cl_base = 0.85 * cl_base_raw
        cd_base = max(0.01, 0.08 * cd_base_raw)
        # Map depower setting onto the single-source baseline curve.
        cl_table = cl_base * (1.0 - 0.45 * trim.sail_flat)
        cd_table = max(0.01, cd_base * (1.0 + 0.35 * trim.sail_flat))
        blend = 0.10
        cl_like = (1.0 - blend) * cl_fallback + blend * cl_table
        cd_like = (1.0 - blend) * cd_fallback + blend * cd_table
    else:
        cl_like = cl_fallback
        cd_like = cd_fallback

    lift = q_air * geometry.sail_area_m2 * cl_like * (1.0 - 0.20 * trim.sail_flat)
    drag = q_air * geometry.sail_area_m2 * cd_like

    drive = lift * np.sin(wind.twa_rad) - drag * np.cos(wind.twa_rad)
    side = lift * np.cos(wind.twa_rad) + drag * np.sin(wind.twa_rad)

    # z-axis is positive downward, so upward aero contribution is negative.
    F_body = np.array([drive, side, -0.03 * lift], dtype=float)

    heel_moment = side * geometry.aero_ce_height_m
    pitch_moment = 0.12 * drive
    yaw_moment = 0.20 * side
    M_body = np.array([heel_moment, pitch_moment, yaw_moment], dtype=float)

    return ForceMoment(
        F_body=F_body,
        M_body=M_body,
        metadata={
            "q_air": q_air,
            "cl_like": cl_like,
            "cd_like": cd_like,
            "aero_data_source": "table" if table_lookup is not None else "fallback",
            "cl_base_raw": cl_base_raw if table_lookup is not None else None,
            "cd_base_raw": cd_base_raw if table_lookup is not None else None,
            "blend_weight_real_aero": 0.10 if table_lookup is not None else 0.0,
        },
    )

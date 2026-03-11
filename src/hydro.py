from __future__ import annotations

import numpy as np

from .foil_polar_data import lookup_cd_profile
from .types import (
    BoatGeometry,
    EnvironmentConfig,
    ForceMoment,
    MassProperties,
    StateVector,
    TrimVector,
)

FULL_FOIL_ENTER_RATIO = 0.98
FULL_FOIL_EXIT_RATIO = 0.92
CL_MAX = 1.20


def _free_surface_factor(submergence_depth_m: float, ref_chord_m: float) -> float:
    if ref_chord_m <= 0.0:
        return 1.0
    h_over_c = submergence_depth_m / ref_chord_m
    return float(np.clip(h_over_c / 2.0, 0.60, 1.00))


def update_mode_with_hysteresis(support_ratio: float, last_mode: str) -> str:
    if last_mode == "full_foiling":
        if support_ratio <= FULL_FOIL_EXIT_RATIO:
            return "semi_foiling"
        return "full_foiling"
    if support_ratio >= FULL_FOIL_ENTER_RATIO:
        return "full_foiling"
    if support_ratio <= 0.50:
        return "displacement"
    return "semi_foiling"


def compute_hydro_force_moment(
    env: EnvironmentConfig,
    geometry: BoatGeometry,
    mass: MassProperties,
    state: StateVector,
    trim: TrimVector,
    twa_rad: float = np.pi / 2.0,
    last_mode: str = "displacement",
) -> tuple[ForceMoment, str]:
    speed = max(state.V_ms, 0.1)
    q_w = 0.5 * env.rho_water * speed**2
    weight_n = mass.mass_kg * env.g

    cl_nominal = (
        0.18
        + 0.90 * trim.elevator_rad
        - 0.20 * abs(state.pitch_rad)
        - 0.05 * state.ride_m
        - 0.15 * abs(state.leeway_rad)
    )
    cl_soft_limit = 0.90 * CL_MAX
    cl_capped = float(np.clip(cl_nominal, -CL_MAX, CL_MAX))

    submergence_m = max(0.01, state.sink_m + 0.20 - 0.40 * state.ride_m)
    k_fs = _free_surface_factor(submergence_m, geometry.foil_ref_chord_m)
    foil_lift = q_w * geometry.foil_area_m2 * cl_capped * k_fs
    support_ratio = max(0.0, foil_lift / max(weight_n, 1e-6))
    mode = update_mode_with_hysteresis(support_ratio, last_mode=last_mode)

    if mode == "full_foiling":
        hull_drag = 0.0006 * q_w * geometry.hull_wetted_area_m2 * (1.0 + 0.08 * state.ride_m)
        buoyancy = 0.0
    elif mode == "semi_foiling":
        hull_drag = 0.0012 * q_w * geometry.hull_wetted_area_m2 * (1.0 + 0.10 * state.ride_m)
        buoyancy = max(0.0, geometry.buoyancy_k_n_per_m * max(state.sink_m + 0.12 - 0.03 * state.ride_m, 0.0))
    else:
        hull_drag = 0.0025 * q_w * geometry.hull_wetted_area_m2 * (1.0 + 0.12 * state.ride_m)
        buoyancy = max(0.0, geometry.buoyancy_k_n_per_m * max(state.sink_m + 0.20 - 0.05 * state.ride_m, 0.0))

    re_local = max(1.0, speed * geometry.foil_ref_chord_m / env.nu_water)
    cd_profile = lookup_cd_profile(re_local, cl_capped)
    cd_profile = cd_profile if cd_profile is not None else (0.002 + 0.004 * cl_capped**2)
    # Interim calibration for imported airfoil-style polars used in waterfoil placeholder model.
    cd_profile_effective = max(0.0015, 0.35 * cd_profile)
    cd_induced = 0.006 * cl_capped**2
    foil_drag = q_w * geometry.foil_area_m2 * (cd_profile_effective + cd_induced)
    lateral_resist = q_w * geometry.foil_area_m2 * 0.15 * state.leeway_rad
    F_body = np.array(
        [
            -(hull_drag + foil_drag),
            -lateral_resist,
            -(foil_lift + buoyancy),
        ],
        dtype=float,
    )

    roll_restoring = -18.0 * state.heel_rad - 8.0 * trim.crew_offset_y_m + 0.010 * foil_lift
    pitch_restoring = -25.0 * state.pitch_rad - 12.0 * trim.elevator_rad + 12.0 * (state.ride_m - 0.10)
    yaw_gain = 11.20 + 6.00 * abs(np.cos(twa_rad))
    yaw_restoring = -(yaw_gain + 1.50 * abs(state.leeway_rad)) * state.leeway_rad - 8.0 * trim.rudder_rad
    M_body = np.array([roll_restoring, pitch_restoring, yaw_restoring], dtype=float)

    return (
        ForceMoment(
            F_body=F_body,
            M_body=M_body,
            metadata={
                "q_w": q_w,
                "cl_nominal": cl_nominal,
                "cl_soft_limit": cl_soft_limit,
                "cl_capped": cl_capped,
                "re_local": re_local,
                "cd_profile": cd_profile,
                "cd_profile_effective": cd_profile_effective,
                "foil_lift": foil_lift,
                "support_ratio": support_ratio,
                "free_surface_factor": k_fs,
            },
        ),
        mode,
    )

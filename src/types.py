from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np


@dataclass(frozen=True)
class EnvironmentConfig:
    rho_air: float = 1.225
    rho_water: float = 1000.0
    nu_air: float = 1.5e-5
    nu_water: float = 1.0e-6
    g: float = 9.81


@dataclass(frozen=True)
class MassProperties:
    mass_kg: float = 12.0
    cg_x_m: float = 0.0
    cg_y_m: float = 0.0
    cg_z_m: float = 0.0


@dataclass(frozen=True)
class BoatGeometry:
    sail_area_m2: float = 1.6
    aero_ce_height_m: float = 1.1
    foil_area_m2: float = 0.12
    foil_ref_chord_m: float = 0.12
    hull_wetted_area_m2: float = 0.9
    buoyancy_k_n_per_m: float = 600.0


@dataclass(frozen=True)
class WindCell:
    tws_kn: float
    twa_deg: float

    @property
    def tws_ms(self) -> float:
        return self.tws_kn * 0.514444

    @property
    def twa_rad(self) -> float:
        return np.deg2rad(self.twa_deg)


@dataclass(frozen=True)
class StateVector:
    # Canonical ordering: [V_ms, leeway_rad, heel_rad, pitch_rad, sink_m, ride_m]
    V_ms: float
    leeway_rad: float
    heel_rad: float
    pitch_rad: float
    sink_m: float
    ride_m: float

    def as_array(self) -> np.ndarray:
        return np.array(
            [self.V_ms, self.leeway_rad, self.heel_rad, self.pitch_rad, self.sink_m, self.ride_m],
            dtype=float,
        )

    @staticmethod
    def from_array(x: np.ndarray) -> "StateVector":
        return StateVector(
            V_ms=float(x[0]),
            leeway_rad=float(x[1]),
            heel_rad=float(x[2]),
            pitch_rad=float(x[3]),
            sink_m=float(x[4]),
            ride_m=float(x[5]),
        )


@dataclass(frozen=True)
class TrimVector:
    rudder_rad: float = 0.0
    elevator_rad: float = 0.0
    sail_flat: float = 0.15
    crew_offset_y_m: float = 0.05


@dataclass(frozen=True)
class ForceMoment:
    F_body: np.ndarray
    M_body: np.ndarray
    metadata: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class ConstraintViolation:
    code: str
    message: str
    value: float
    limit: float
    hard: bool


@dataclass(frozen=True)
class ConstraintReport:
    violations: List[ConstraintViolation] = field(default_factory=list)
    soft_penalty: float = 0.0

    @property
    def has_hard_violation(self) -> bool:
        return any(v.hard for v in self.violations)


@dataclass(frozen=True)
class EquilibriumResult:
    state: StateVector
    trim: TrimVector
    residual: np.ndarray
    converged: bool
    iterations: int
    method_used: str
    mode: str
    force_breakdown: Dict[str, ForceMoment]
    constraints: ConstraintReport


@dataclass(frozen=True)
class TrimOptimizationResult:
    wind_cell: WindCell
    best_trim: TrimVector
    equilibrium: EquilibriumResult
    objective_value: float
    evaluations: int
    converged: bool

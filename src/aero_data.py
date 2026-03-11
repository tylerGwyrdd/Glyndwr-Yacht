from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class AeroTable:
    awa_rad: np.ndarray
    cl: np.ndarray
    cd: np.ndarray


_CACHE: AeroTable | None = None


def _load_table(path: Path) -> AeroTable | None:
    if not path.exists():
        return None
    awa = []
    cl = []
    cd = []
    with path.open("r", encoding="utf-8") as fp:
        reader = csv.DictReader(fp)
        for row in reader:
            try:
                awa.append(float(row["awa_rad"]))
                cl.append(float(row["cl"]))
                cd.append(float(row["cd"]))
            except Exception:
                continue
    if len(awa) < 2:
        return None
    awa_arr = np.array(awa, dtype=float)
    cl_arr = np.array(cl, dtype=float)
    cd_arr = np.array(cd, dtype=float)
    order = np.argsort(awa_arr)
    return AeroTable(awa_rad=awa_arr[order], cl=cl_arr[order], cd=cd_arr[order])


def get_aero_table() -> AeroTable | None:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    _CACHE = _load_table(Path("data/real/processed/aero_coefficients_perez_wagner_aoa10.csv"))
    return _CACHE


def lookup_cl_cd(awa_rad: float) -> tuple[float, float] | None:
    table = get_aero_table()
    if table is None:
        return None
    cl = float(np.interp(awa_rad, table.awa_rad, table.cl, left=table.cl[0], right=table.cl[-1]))
    cd = float(np.interp(awa_rad, table.awa_rad, table.cd, left=table.cd[0], right=table.cd[-1]))
    return cl, cd

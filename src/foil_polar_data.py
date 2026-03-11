from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class PolarTable:
    re_values: np.ndarray
    cl_by_re: list[np.ndarray]
    cd_by_re: list[np.ndarray]


_CACHE: PolarTable | None = None


def _load_table(path: Path) -> PolarTable | None:
    if not path.exists():
        return None
    rows = []
    with path.open("r", encoding="utf-8") as fp:
        reader = csv.DictReader(fp)
        for row in reader:
            try:
                re = float(row["re"])
                mach = float(row.get("mach", "0") or 0.0)
                cl = float(row["cl"])
                cd = float(row["cd_profile"])
                method = row.get("method", "")
            except Exception:
                continue
            rows.append((re, mach, cl, cd, method))
    if not rows:
        return None

    # Prefer mach~0 and XFOIL-like rows when available.
    preferred = [r for r in rows if abs(r[1]) <= 1e-6 and "xfoil" in r[4].lower()]
    use_rows = preferred if preferred else [r for r in rows if abs(r[1]) <= 1e-6] or rows

    re_sorted = sorted({r[0] for r in use_rows})
    cl_by_re = []
    cd_by_re = []
    valid_re = []
    for re in re_sorted:
        group = sorted((r for r in use_rows if r[0] == re), key=lambda x: x[2])
        cl = np.array([g[2] for g in group], dtype=float)
        cd = np.array([g[3] for g in group], dtype=float)
        keep = np.isfinite(cl) & np.isfinite(cd)
        cl = cl[keep]
        cd = cd[keep]
        if cl.size < 2:
            continue
        # Ensure monotonic x for interpolation.
        order = np.argsort(cl)
        cl_by_re.append(cl[order])
        cd_by_re.append(cd[order])
        valid_re.append(re)
    if not cl_by_re:
        return None

    return PolarTable(re_values=np.array(valid_re, dtype=float), cl_by_re=cl_by_re, cd_by_re=cd_by_re)


def get_polar_table() -> PolarTable | None:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    _CACHE = _load_table(Path("data/real/processed/foil_section_polars_naca0012.csv"))
    return _CACHE


def lookup_cd_profile(re_target: float, cl_target: float) -> float | None:
    table = get_polar_table()
    if table is None:
        return None

    idx = int(np.argmin(np.abs(table.re_values - re_target)))
    cl = table.cl_by_re[idx]
    cd = table.cd_by_re[idx]
    return float(np.interp(cl_target, cl, cd, left=cd[0], right=cd[-1]))

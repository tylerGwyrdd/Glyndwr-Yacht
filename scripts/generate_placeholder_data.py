from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


def write_aero_table(path: Path) -> None:
    rows = []
    for awa_deg in range(20, 171, 10):
        awa_rad = np.deg2rad(awa_deg)
        cl = max(0.10, 1.05 - 0.0035 * (awa_deg - 70) ** 2 / 10.0)
        cd = 0.11 + 0.015 * (1.0 - np.cos(awa_rad))
        rows.append({"awa_rad": f"{awa_rad:.6f}", "cl": f"{cl:.6f}", "cd": f"{cd:.6f}", "trim_tag": "baseline"})

    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["awa_rad", "cl", "cd", "trim_tag"])
        writer.writeheader()
        writer.writerows(rows)


def write_foil_polars(path: Path) -> None:
    rows = []
    re_values = [100000, 200000, 300000, 500000]
    cl_values = np.linspace(-0.8, 1.2, 11)
    for re in re_values:
        for cl in cl_values:
            cd_profile = 0.010 + 0.006 * cl * cl + 50000.0 / re * 0.001
            rows.append({"re": re, "cl": f"{cl:.6f}", "cd_profile": f"{cd_profile:.6f}", "tag": "baseline"})

    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["re", "cl", "cd_profile", "tag"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    out_dir = Path("data/placeholder")
    out_dir.mkdir(parents=True, exist_ok=True)
    write_aero_table(out_dir / "aero_coefficients.csv")
    write_foil_polars(out_dir / "foil_section_polars.csv")


if __name__ == "__main__":
    main()

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


def cl_aoa10(theta_ap_deg: float) -> float:
    # Source: Perez (2022), quoting Wagner/Proelss sail data curve-fit example.
    return (
        2.370286e-06 * theta_ap_deg**3
        - 8.721324e-04 * theta_ap_deg**2
        + 8.053825e-02 * theta_ap_deg
        - 8.117323e-01
    )


def cd_aoa10(theta_ap_deg: float) -> float:
    # Source: Perez (2022), quoting Wagner/Proelss sail data curve-fit example.
    return (
        8.205687e-08 * theta_ap_deg**4
        - 1.928333e-05 * theta_ap_deg**3
        + 1.256630e-03 * theta_ap_deg**2
        - 1.094621e-02 * theta_ap_deg
        + 2.100036e-02
    )


def main() -> None:
    out_path = Path("data/real/processed/aero_coefficients_perez_wagner_aoa10.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for awa_deg in range(20, 181, 2):
        cl = cl_aoa10(float(awa_deg))
        cd = max(0.002, cd_aoa10(float(awa_deg)))
        rows.append(
            {
                "awa_deg": f"{awa_deg:.1f}",
                "awa_rad": f"{np.deg2rad(awa_deg):.8f}",
                "cl": f"{cl:.8f}",
                "cd": f"{cd:.8f}",
                "trim_tag": "aoa10_curvefit",
                "source": "Perez2022_WagnerProelss_curvefit_example",
            }
        )

    with out_path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["awa_deg", "awa_rad", "cl", "cd", "trim_tag", "source"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()

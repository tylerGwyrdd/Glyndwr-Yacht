from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

NS = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
SHEET_PATTERN = re.compile(r"^\d+\.\s*Re\s+\d+k", re.IGNORECASE)


def _cell_text(cell: ET.Element) -> str:
    t = cell.attrib.get("t")
    if t == "inlineStr":
        node = cell.find("a:is/a:t", NS)
        return "" if node is None or node.text is None else node.text
    node = cell.find("a:v", NS)
    return "" if node is None or node.text is None else node.text


def _parse_float(value: str) -> float | None:
    try:
        return float(value)
    except Exception:
        return None


def _iter_sheets(zipf: zipfile.ZipFile) -> list[tuple[str, str]]:
    wb = ET.fromstring(zipf.read("xl/workbook.xml"))
    rels = ET.fromstring(zipf.read("xl/_rels/workbook.xml.rels"))
    relmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}

    sheets = []
    for sheet in wb.findall(".//a:sheets/a:sheet", NS):
        name = sheet.attrib["name"]
        rid = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        target = relmap[rid].lstrip("/")
        if not target.startswith("xl/"):
            target = "xl/" + target
        sheets.append((name, target))
    return sheets


def import_polar_workbook(xlsx_path: Path, out_csv_path: Path) -> int:
    rows_out: list[dict] = []
    with zipfile.ZipFile(xlsx_path) as zipf:
        for sheet_name, target in _iter_sheets(zipf):
            if not SHEET_PATTERN.search(sheet_name):
                continue
            ws = ET.fromstring(zipf.read(target))
            rows = ws.findall(".//a:sheetData/a:row", NS)
            if len(rows) < 15:
                continue

            airfoil = "NACA0012"
            method = "unknown"
            re_value = None
            mach_value = None

            for row in rows[:11]:
                cells = row.findall("a:c", NS)
                if not cells:
                    continue
                first = _cell_text(cells[0]).strip()
                if row.attrib.get("r") == "2" and first:
                    airfoil = first
                if first.startswith("Re:") and len(cells) >= 2:
                    re_value = _parse_float(_cell_text(cells[1]))
                if first.startswith("Mach:") and len(cells) >= 2:
                    mach_value = _parse_float(_cell_text(cells[1]))
                first_upper = first.upper()
                if (
                    "XFOIL" in first_upper
                    or "JAVAFOIL" in first_upper
                    or "CALCFOIL" in first_upper
                    or "PANEL" in first_upper
                    or "EPPLER" in first_upper
                ):
                    method = first

            for row in rows[11:]:
                cells = row.findall("a:c", NS)
                if len(cells) < 3:
                    continue
                alpha_deg = _parse_float(_cell_text(cells[0]))
                cl = _parse_float(_cell_text(cells[1]))
                cd = _parse_float(_cell_text(cells[2]))
                cm = _parse_float(_cell_text(cells[3])) if len(cells) >= 4 else None
                if alpha_deg is None or cl is None or cd is None:
                    continue
                rows_out.append(
                    {
                        "airfoil": airfoil or "NACA0012",
                        "method": method or "unknown",
                        "re": f"{(re_value or 0.0):.0f}",
                        "mach": f"{(mach_value or 0.0):.2f}",
                        "alpha_deg": f"{alpha_deg:.6f}",
                        "alpha_rad": f"{np.deg2rad(alpha_deg):.8f}",
                        "cl": f"{cl:.6f}",
                        "cd_profile": f"{cd:.6f}",
                        "cm": "" if cm is None else f"{cm:.6f}",
                        "source_sheet": sheet_name,
                    }
                )

    out_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with out_csv_path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(
            fp,
            fieldnames=[
                "airfoil",
                "method",
                "re",
                "mach",
                "alpha_deg",
                "alpha_rad",
                "cl",
                "cd_profile",
                "cm",
                "source_sheet",
            ],
        )
        writer.writeheader()
        writer.writerows(rows_out)
    return len(rows_out)


def main() -> None:
    src = Path("data/real/raw/naca0012_bigfoil.xlsx")
    dst = Path("data/real/processed/foil_section_polars_naca0012.csv")
    count = import_polar_workbook(src, dst)
    print(f"wrote {count} rows to {dst}")


if __name__ == "__main__":
    main()

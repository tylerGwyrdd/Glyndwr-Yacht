# Real Data Sources

## Foil Polar Dataset (Integrated)
- Dataset: NACA0012 polar workbook
- Source page: https://bigfoil.com/D/ed677818-5a94-4df6-8006-2eebed47df40_infoDAT.php
- Direct file used: https://bigfoil.com/polars/ed677818-5a94-4df6-8006-2eebed47df40.xlsx
- Retrieved: 2026-03-02
- Imported by: `scripts/import_real_foil_polars.py`
- Processed output: `data/real/processed/foil_section_polars_naca0012.csv`

## Notes
- Raw workbook includes multiple methods and Reynolds/Mach combinations.
- Runtime lookup currently prefers `Mach ~= 0` and `XFOIL` rows when available.

## Aero Coefficient Dataset (Integrated)
- Derived table: `data/real/processed/aero_coefficients_perez_wagner_aoa10.csv`
- Generation script: `scripts/generate_real_aero_from_perez.py`
- Primary source document:
  - https://www.webb.edu/wp-content/uploads/2023/02/WI-SISD22-10-Perez-VPP-Dynamic-Open-Source-Velocity-Prediction-Program-VPP-25-Oct-2022.pdf
- In-document cited origin of underlying sail test data:
  - Proelss (1967) wind tunnel dataset, translated at `www.jmwe.org` (as stated in the source document).
- Implemented polynomial in script comes from the source document's explicit example:
  - `cl(theta_ap)` and `cd(theta_ap)` for 10 degree sail angle of attack.

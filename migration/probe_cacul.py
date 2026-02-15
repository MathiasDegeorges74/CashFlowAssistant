"""Probe CACUL CHQ 08 sheet: parameters + date row + category labels."""
import os
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
print("All sheets:", wb.sheetnames)

for name in wb.sheetnames:
    if "CACUL" in name.upper() or "CALCUL" in name.upper():
        print(f"\n=== Sheet: {name} ===")
        ws = wb[name]
        print(f"Dimensions: {ws.dimensions}, max_row={ws.max_row}, max_col={ws.max_column}")

        # Dump param rows (1-15) x cols A-F
        print("\n--- Parameter area (rows 1-15, cols A-F) ---")
        for row in ws.iter_rows(min_row=1, max_row=15, min_col=1, max_col=6, values_only=False):
            parts = []
            for c in row:
                parts.append(f"{c.coordinate}={c.value!r}")
            print("  " + " | ".join(parts))

        # Dump date row (row at lignedate param) — read row 13 col C for lignedate
        lignedate_val = ws.cell(row=13, column=3).value
        print(f"\nlignedate param (C13) = {lignedate_val}")
        if lignedate_val and isinstance(lignedate_val, (int, float)):
            lignedate = int(lignedate_val)
            print(f"\n--- Date boundary row (row {lignedate}, cols A-Z) ---")
            for c in ws[lignedate]:
                if c.value is not None:
                    print(f"  {c.coordinate} = {c.value!r}")

        # Dump category labels area
        prem_intitule = ws.cell(row=6, column=3).value
        dern_intitule = ws.cell(row=7, column=3).value
        col_intitule = ws.cell(row=8, column=3).value
        print(f"\nCategory labels: rows {prem_intitule}-{dern_intitule}, col {col_intitule}")
        if all(isinstance(v, (int, float)) for v in [prem_intitule, dern_intitule, col_intitule]):
            for r in range(int(prem_intitule), int(dern_intitule) + 1):
                cell = ws.cell(row=r, column=int(col_intitule))
                print(f"  Row {r}: {cell.value!r}")

        # Show first few data rows (aggregated values)
        print(f"\n--- Sample data (rows {prem_intitule}-{prem_intitule}+2, cols up to 10) ---")
        if prem_intitule:
            for row in ws.iter_rows(min_row=int(prem_intitule), max_row=int(prem_intitule)+2,
                                     min_col=1, max_col=min(15, ws.max_column), values_only=False):
                parts = []
                for c in row:
                    if c.value is not None:
                        parts.append(f"{c.coordinate}={c.value!r}")
                print("  " + " | ".join(parts))

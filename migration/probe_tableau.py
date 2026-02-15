"""Probe TABLEAU DE BORD sheet: structure, sections, formulas, layout."""
import os
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
ws = wb["TABLEAU DE BORD"]

print(f"Sheet: TABLEAU DE BORD")
print(f"Dimensions: {ws.dimensions}, max_row={ws.max_row}, max_col={ws.max_column}")
print()

# Dump all non-empty cells to understand structure
print("=== All non-empty cells (value snapshot) ===")
for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column, values_only=False):
    parts = []
    for c in row:
        if c.value is not None:
            parts.append(f"{c.coordinate}={c.value!r}")
    if parts:
        print(f"  Row {row[0].row}: {' | '.join(parts)}")

# Also load with formulas to see references
print("\n\n=== Formulas (non data_only) ===")
wb2 = load_workbook(WB_PATH, keep_vba=True, data_only=False)
ws2 = wb2["TABLEAU DE BORD"]
for row in ws2.iter_rows(min_row=1, max_row=ws2.max_row, min_col=1, max_col=ws2.max_column, values_only=False):
    parts = []
    for c in row:
        if c.value is not None and isinstance(c.value, str) and c.value.startswith("="):
            parts.append(f"{c.coordinate}={c.value}")
    if parts:
        print(f"  Row {row[0].row}: {' | '.join(parts)}")

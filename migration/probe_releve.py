"""Probe the RELEVE CCHQ sheet: dimensions, headers, sample rows, and color usage."""
import os
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")
SHEET = "RELEVE CCHQ"

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
if SHEET not in wb.sheetnames:
    print(f"Sheet '{SHEET}' not found. Available: {wb.sheetnames}")
    raise SystemExit(1)

ws = wb[SHEET]
print(f"Sheet: {SHEET}")
print(f"Dimensions: {ws.dimensions}")
print(f"Max row: {ws.max_row}, Max col: {ws.max_column}")
print()

# Print first 3 rows (headers + sample)
print("=== First 5 rows (all columns) ===")
for i, row in enumerate(ws.iter_rows(min_row=1, max_row=5, max_col=ws.max_column, values_only=False), 1):
    vals = []
    for cell in row:
        v = cell.value
        # Also show fill info for non-empty cells
        fill_type = cell.fill.fill_type
        fg_type = getattr(cell.fill.fgColor, 'type', None)
        vals.append(f"col{cell.column}={v!r} (fill={fill_type}, fg_type={fg_type})")
    print(f"Row {i}: {' | '.join(vals)}")
print()

# Print headers (row 1)
print("=== Column headers ===")
for cell in ws[1]:
    print(f"  Col {cell.column} ({cell.coordinate}): {cell.value!r}")
print()

# Count non-empty rows and show last few
print("=== Last 5 data rows ===")
last_rows = []
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column, values_only=False):
    has_data = any(c.value is not None for c in row)
    if has_data:
        last_rows.append(row)
        if len(last_rows) > 5:
            last_rows.pop(0)

for row in last_rows:
    vals = []
    for cell in row:
        vals.append(f"{cell.value!r}")
    print(f"Row {row[0].row}: {' | '.join(vals)}")

print(f"\nTotal data rows (non-empty): approx {ws.max_row - 1}")

# Sample: find which columns are typically colored
print("\n=== Color usage sample (rows 2-11) ===")
for row in ws.iter_rows(min_row=2, max_row=min(11, ws.max_row), max_col=ws.max_column, values_only=False):
    colored = []
    for cell in row:
        if cell.fill.fill_type == "solid":
            fg = cell.fill.fgColor
            fg_type = getattr(fg, 'type', None)
            colored.append(f"col{cell.column}(fg_type={fg_type})")
    if colored:
        print(f"  Row {row[0].row}: colored cols = {', '.join(colored)}")

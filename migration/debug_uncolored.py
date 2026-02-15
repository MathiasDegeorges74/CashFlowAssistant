"""Debug the 55 'uncolored' rows — dump raw fill properties."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from extract_colours import get_theme_colors, resolve_color
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
theme_colors = get_theme_colors(wb)
ws = wb["RELEVE CCHQ"]

print("=== All 'uncolored' rows — raw fill details ===\n")
count = 0
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=4, values_only=False):
    date_cell, lib_cell, debit_cell, credit_cell = row
    if lib_cell.value is None:
        continue

    hex_c = resolve_color(lib_cell, theme_colors)

    # Check if it's considered "uncolored" by our logic
    if hex_c and hex_c not in ("000000", "FFFFFF"):
        continue

    count += 1
    fg = lib_cell.fill.fgColor
    bg = lib_cell.fill.bgColor
    print(f"Row {lib_cell.row}: value={str(lib_cell.value)[:70]!r}")
    print(f"  fill_type={lib_cell.fill.fill_type}")
    print(f"  fg: type={getattr(fg, 'type', None)} rgb={getattr(fg, 'rgb', None)} "
          f"theme={fg.theme if hasattr(fg, '_theme') else '?'} tint={getattr(fg, 'tint', None)}")
    print(f"  bg: type={getattr(bg, 'type', None)} rgb={getattr(bg, 'rgb', None)} "
          f"theme={bg.theme if hasattr(bg, '_theme') else '?'} tint={getattr(bg, 'tint', None)}")
    print(f"  resolved hex={hex_c}")
    print()

    if count >= 20:
        print(f"... (showing first 20 of uncolored rows)")
        break

print(f"\nTotal uncolored: {count}+")

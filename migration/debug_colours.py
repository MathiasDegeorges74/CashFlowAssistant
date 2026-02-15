"""Dump raw cell info for the 8x7 Couleurs grid to understand color storage."""
import os
from openpyxl import load_workbook
from openpyxl.styles.colors import COLOR_INDEX

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
sheet = wb["Couleurs"]

print(f"Sheet dimensions: {sheet.dimensions}")
print(f"Max row={sheet.max_row}, max col={sheet.max_column}")
print()

count = 0
for row in sheet.iter_rows(min_row=1, max_row=7, min_col=1, max_col=8):
    for cell in row:
        fill = cell.fill
        fg = fill.fgColor
        bg = fill.bgColor
        val = cell.value
        if val:
            val = str(val).strip()

        # Extract all possible color attributes
        fg_type = getattr(fg, 'type', None)
        fg_rgb = getattr(fg, 'rgb', None)
        fg_indexed = getattr(fg, 'indexed', None)
        fg_theme = getattr(fg, 'theme', None)
        fg_tint = getattr(fg, 'tint', None)

        bg_type = getattr(bg, 'type', None)
        bg_rgb = getattr(bg, 'rgb', None)
        bg_indexed = getattr(bg, 'indexed', None)
        bg_theme = getattr(bg, 'theme', None)
        bg_tint = getattr(bg, 'tint', None)

        fill_type = fill.fill_type  # 'solid', 'patternFill', None, etc.

        print(f"[{cell.row},{cell.column}] value={val!r}")
        print(f"  fill_type={fill_type}")
        print(f"  fg: type={fg_type} rgb={fg_rgb} indexed={fg_indexed} theme={fg_theme} tint={fg_tint}")
        print(f"  bg: type={bg_type} rgb={bg_rgb} indexed={bg_indexed} theme={bg_theme} tint={bg_tint}")

        if val:
            count += 1

print(f"\nTotal cells with values: {count}")

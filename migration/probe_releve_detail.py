"""Probe RELEVE CCHQ: count colored vs uncolored rows, sample both."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from extract_colours import get_theme_colors, resolve_color
from openpyxl import load_workbook
import csv

HERE = os.path.dirname(os.path.dirname(__file__))
WB_PATH = os.path.join(HERE, "legacy", "COMPTES_EVO_2024_V7_light.xlsm")
COLOURS_CSV = os.path.join(HERE, "migration", "colours_mapping.csv")

# Load colour mapping
colour_to_label = {}
with open(COLOURS_CSV, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        colour_to_label[row["hex_color"]] = row["label"]

wb = load_workbook(WB_PATH, keep_vba=True, data_only=True)
theme_colors = get_theme_colors(wb)
ws = wb["RELEVE CCHQ"]

colored_count = 0
uncolored_count = 0
matched_count = 0
unmatched_colors = set()
sample_colored = []
sample_uncolored = []

for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=4, values_only=False):
    date_cell, lib_cell, debit_cell, credit_cell = row
    if lib_cell.value is None:
        continue

    hex_c = resolve_color(lib_cell, theme_colors)
    label = colour_to_label.get(hex_c) if hex_c else None

    if hex_c and hex_c != "000000":
        colored_count += 1
        if label:
            matched_count += 1
        else:
            unmatched_colors.add(hex_c)
        if len(sample_colored) < 10:
            sample_colored.append((row[0].row, date_cell.value, str(lib_cell.value)[:60], hex_c, label))
    else:
        uncolored_count += 1
        if len(sample_uncolored) < 5:
            sample_uncolored.append((row[0].row, date_cell.value, str(lib_cell.value)[:60]))

print(f"Total rows with data: {colored_count + uncolored_count}")
print(f"Colored (categorized): {colored_count}")
print(f"  Matched to known label: {matched_count}")
print(f"  Unmatched colors: {colored_count - matched_count}")
print(f"Uncolored (uncategorized): {uncolored_count}")
print()

if unmatched_colors:
    print(f"Unmatched color hex values: {sorted(unmatched_colors)}")
    print()

print("=== Sample colored rows ===")
for r, d, lib, hx, lbl in sample_colored:
    print(f"  Row {r}: date={d}, lib={lib}, color=#{hx}, label={lbl}")

print()
print("=== Sample uncolored rows ===")
for r, d, lib in sample_uncolored:
    print(f"  Row {r}: date={d}, lib={lib}")

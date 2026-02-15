"""Extract the color → category mapping from the Couleurs sheet.

The Couleurs sheet mirrors Excel's color-picker grid (up to 10 cols × 7 rows).
Colors are stored as either:
  - direct RGB  (type='rgb',  rgb='FFRRGGBB')
  - theme color (type='theme', theme=0-9, tint=-1..+1)

Theme colors must be resolved via the workbook's theme XML, then tint-adjusted.
"""

import csv
import os
import argparse
import sys
import xml.etree.ElementTree as ET
from openpyxl import load_workbook

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core.config import DIR_IN, PROJECT_ROOT

DEFAULT_NAME = "COMPTES_EVO_2024_V7_light.xlsm"
HERE = PROJECT_ROOT
WB_PATH_DEFAULT = os.path.join(DIR_IN, DEFAULT_NAME)
WB_PATH_LEGACY = os.path.join(HERE, "legacy", DEFAULT_NAME)
SHEET_NAME = "Couleurs"
OUT_CSV = os.path.join(HERE, "migration", "colours_mapping.csv")


def parse_args():
    p = argparse.ArgumentParser(description="Extract color->label mapping from workbook")
    p.add_argument("workbook", nargs="?", help="Path to the .xlsm workbook", default=None)
    return p.parse_args()


# ---------------------------------------------------------------------------
# Theme color resolution
# ---------------------------------------------------------------------------

def get_theme_colors(wb):
    """Parse the workbook theme XML and return a list of base RGB hex strings.

    Excel themes define 12 base colors in this order:
      dk1, lt1, dk2, lt2, accent1..accent6, hlink, folHlink
    openpyxl's theme indices 0-9 map to the first 10 of these.
    """
    NS = {
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    theme_xml = wb.loaded_theme
    if isinstance(theme_xml, bytes):
        theme_xml = theme_xml.decode("utf-8")
    root = ET.fromstring(theme_xml)

    # Locate <a:clrScheme>
    clr_scheme = root.find(".//a:themeElements/a:clrScheme", NS)
    if clr_scheme is None:
        raise RuntimeError("Could not find clrScheme in theme XML")

    color_names = [
        "dk1", "lt1", "dk2", "lt2",
        "accent1", "accent2", "accent3", "accent4",
        "accent5", "accent6", "hlink", "folHlink",
    ]
    colors = []
    for name in color_names:
        elem = clr_scheme.find(f"a:{name}", NS)
        if elem is None:
            colors.append("000000")
            continue
        srgb = elem.find("a:srgbClr", NS)
        if srgb is not None:
            colors.append(srgb.get("val", "000000"))
            continue
        sys_clr = elem.find("a:sysClr", NS)
        if sys_clr is not None:
            colors.append(sys_clr.get("lastClr", "000000"))
            continue
        colors.append("000000")
    return colors


def apply_tint(rgb_hex: str, tint: float) -> str:
    """Apply an Excel tint value to an RGB hex string.

    Positive tint → blend toward white (lighten).
    Negative tint → blend toward black (darken).
    """
    r = int(rgb_hex[0:2], 16)
    g = int(rgb_hex[2:4], 16)
    b = int(rgb_hex[4:6], 16)

    def _tint_channel(c, t):
        if t < 0:
            return int(c * (1.0 + t) + 0.5)
        else:
            return int(c * (1.0 - t) + 255 * t + 0.5)

    r2 = max(0, min(255, _tint_channel(r, tint)))
    g2 = max(0, min(255, _tint_channel(g, tint)))
    b2 = max(0, min(255, _tint_channel(b, tint)))
    return f"{r2:02X}{g2:02X}{b2:02X}"


def resolve_color(cell, theme_colors):
    """Return a 6-char uppercase hex RGB string for the cell's fill color, or None."""
    fill = cell.fill
    if fill.fill_type is None:
        return None

    fg = fill.fgColor
    fg_type = getattr(fg, "type", None)

    if fg_type == "rgb":
        raw = str(fg.rgb)
        # Strip alpha channel (AARRGGBB → RRGGBB)
        if len(raw) == 8:
            raw = raw[2:]
        if raw == "000000" and fill.fill_type is None:
            return None
        return raw.upper()

    if fg_type == "theme":
        theme_idx = fg.theme
        tint = fg.tint or 0.0
        if 0 <= theme_idx < len(theme_colors):
            base = theme_colors[theme_idx]
            return apply_tint(base, tint).upper()
        return None

    return None


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

# Known color aliases (Excel sometimes shifts exact RGB values)
COLOR_ALIASES = {
    "EE0000": "FF0000",  # both are "loyer" red
}


def extract_colours(workbook_path=None):
    """Extract color→label mapping from the Couleurs sheet.

    Returns dict {hex_color: label} and the loaded workbook.
    """
    wb_path = workbook_path or WB_PATH_DEFAULT
    if not os.path.exists(wb_path):
        if os.path.exists(WB_PATH_LEGACY):
            wb_path = WB_PATH_LEGACY
        else:
            print(f"Workbook not found at {wb_path} or {WB_PATH_LEGACY}")
            raise SystemExit(1)

    wb = load_workbook(wb_path, keep_vba=True, data_only=True)
    if SHEET_NAME not in wb.sheetnames:
        print(f"Sheet '{SHEET_NAME}' not found. Available sheets: {wb.sheetnames}")
        raise SystemExit(1)

    theme_colors = get_theme_colors(wb)
    print(f"Theme base colors: {theme_colors}")

    sheet = wb[SHEET_NAME]
    max_col = sheet.max_column or 8

    m = {}  # resolved_hex -> label
    for row in sheet.iter_rows(min_row=1, max_row=7, min_col=1, max_col=max_col):
        for cell in row:
            label = cell.value
            if not label or not isinstance(label, str) or not label.strip():
                continue
            label = label.strip()
            hex_color = resolve_color(cell, theme_colors)
            if hex_color:
                m[hex_color] = label

    for alias, canonical in COLOR_ALIASES.items():
        if canonical in m and alias not in m:
            m[alias] = m[canonical]

    # Write CSV
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["hex_color", "label"])
        for hex_color, label in sorted(m.items()):
            writer.writerow([hex_color, label])

    print(f"\nWrote {len(m)} color→label mappings to {OUT_CSV}\n")
    for hex_color, label in sorted(m.items(), key=lambda x: x[1].lower()):
        print(f"  #{hex_color}  →  {label}")

    return m, wb


if __name__ == "__main__":
    args = parse_args()
    extract_colours(workbook_path=args.workbook)

"""Export RELEVE CCHQ transactions to CSV with resolved categories.

Reads the legacy workbook, resolves each row's colour to a category slug,
and writes a clean CSV to %LOCALAPPDATA%/BudgetAnalyser/Converted/transactions.csv.
"""

import csv
import os
import sys

# Allow imports from migration/ and project root
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from extract_colours import get_theme_colors, resolve_color, apply_tint
from core.config import TRANSACTIONS_CSV, DIR_IN, ensure_dirs, PROJECT_ROOT
from openpyxl import load_workbook

COLOURS_CSV = os.path.join(PROJECT_ROOT, "migration", "colours_mapping.csv")
# Workbook: prefer external In/ folder, fall back to legacy/ in repo
DEFAULT_WORKBOOK = "COMPTES_EVO_2024_V7_light.xlsm"
_WB_IN = os.path.join(DIR_IN, DEFAULT_WORKBOOK)
_WB_LEGACY = os.path.join(PROJECT_ROOT, "legacy", DEFAULT_WORKBOOK)
WB_PATH = _WB_IN if os.path.exists(_WB_IN) else _WB_LEGACY
OUT_CSV = TRANSACTIONS_CSV

# ---------------------------------------------------------------------------
# Category model (from categories_proposal.md v2)
# ---------------------------------------------------------------------------

CATEGORIES = {
    # slug: (canonical_name, colour_hex, type, sub_type, label)
    # --- Expenses Fix ---
    "loyer":                 ("Loyer",                  "FF0000", "expense", "fix",          "Logement"),
    "eau":                   ("Eau",                    "C00000", "expense", "fix",          "Logement"),
    "electricite":           ("Électricité",            "773F19", "expense", "fix",          "Logement"),
    "internet":              ("Internet / Box",         "B25E25", "expense", "fix",          "Logement"),
    "assurance_habitation":  ("Assurance Habitation",   "ED7D31", "expense", "fix",          "Logement"),
    "telephone":             ("Téléphone",              "F4B183", "expense", "fix",          "Logement"),
    "responsabilite_civile": ("Responsabilité Civile",  "F8CBAD", "expense", "fix",          "Logement"),
    "cotisation_banque":     ("Cotisation Banque",      "FBE5D6", "expense", "fix",          "Banque"),
    "virement_pel":          ("Virement PEL",           "DBDBDB", "expense", "fix",          "Épargne"),
    "remboursement_pret":    ("Remboursement Prêt",     "C9C9C9", "expense", "fix",          "Épargne"),
    # --- Expenses Variable ---
    "courses":               ("Courses",                "00B0F0", "expense", "variable",     "Alimentation"),
    "restaurant_universitaire": ("Restaurant Universitaire", "4474A0", "expense", "variable", "Alimentation"),
    "essence":               ("Essence",                "806000", "expense", "variable",     "Transport"),
    "peage_parking":         ("Péage & Parking",        "BF9000", "expense", "variable",     "Transport"),
    "assurance_auto":        ("Assurance Auto",         "FFC000", "expense", "variable",     "Transport"),
    "entretien_voiture":     ("Entretien Voiture",      "FFD966", "expense", "variable",     "Transport"),
    "frais_deplacement":     ("Frais Déplacement",      "B4C7E7", "expense", "variable",     "Transport"),
    "pharmacie":             ("Pharmacie",              "E7E6E6", "expense", "variable",     "Santé"),
    "medecin":               ("Médecin",                "ADADAD", "expense", "variable",     "Santé"),
    "lentilles":             ("Lentilles",              "747373", "expense", "variable",     "Santé"),
    "impots":                ("Impôts",                 "223962", "expense", "variable",     "Impôts"),
    "divers":                ("Divers",                 "DEEBF7", "expense", "variable",     "Divers"),
    # --- Expenses Exceptionnel ---
    "cadeau":                ("Cadeau",                 "F5F5F5", "expense", "exceptionnel", "Sorties"),
    "resto_sorties":         ("Restaurant & Sorties",   "2E4E6B", "expense", "exceptionnel", "Sorties"),
    "bar_soirees":           ("Bar & Soirées",          "BDD7EE", "expense", "exceptionnel", "Sorties"),
    "fringues":              ("Fringues",               "0070C0", "expense", "exceptionnel", "Shopping"),
    "vacances":              ("Vacances",               "FFFFFF", "expense", "exceptionnel", "Vacances"),
    "loisir":                ("Loisir",                 "5B9BD5", "expense", "exceptionnel", "Loisirs"),
    "sport":                 ("Sport",                  "9DC3E6", "expense", "exceptionnel", "Loisirs"),
    "voiture_loisir":        ("Voiture Loisir",         "FFE699", "expense", "exceptionnel", "Voiture Loisir"),
    "pieces_modifs":         ("Pièces & Modifications", "FFF2CC", "expense", "exceptionnel", "Voiture Loisir"),
    "exceptionnel":          ("Exceptionnel",           "FAFAFA", "expense", "exceptionnel", "Exceptionnel"),
    "amendes":               ("Amendes",                "8FAADC", "expense", "exceptionnel", "Exceptionnel"),
    "frais_pro":             ("Frais Professionnels",   "DAE3F3", "expense", "exceptionnel", "Professionnel"),
    # --- Income ---
    "salaire":               ("Salaire",                "00B050", "income",  "fix",          "Salaire"),
    "lydia":                 ("Lydia",                  "548235", "income",  "variable",     "Revenus Annexes"),
    "blablacar":             ("BlaBlaCar",              "A9CE91", "income",  "variable",     "Revenus Annexes"),
    "remb_mutuelle":         ("Remboursement Mutuelle", "C6DEB5", "income",  "variable",     "Remboursements"),
    "bourse":                ("Bourse",                 "FFFF00", "income",  "exceptionnel", "Aides"),
    "remb_cadeau":           ("Remboursement Cadeau",   "70AD47", "income",  "exceptionnel", "Remboursements"),
    "remb_frais":            ("Remboursement Frais",    "E2EFDA", "income",  "exceptionnel", "Remboursements"),
    # --- Transfers ---
    "retraits":              ("Retraits (DAB)",         "F1F0F0", "transfer", None,          "DAB"),
    "retrait_salaire":       ("Retrait Salaire",        "335693", "transfer", None,          "Virements"),
    "gestion_retrait":       ("Gestion Retrait",        "002060", "transfer", None,          "Épargne"),
    "gestion_depot":         ("Gestion Dépôt",          "7030A0", "transfer", None,          "Épargne"),
}

# Build reverse lookup: colour_hex -> slug
_colour_to_slug = {}
for slug, (_, hex_c, *_rest) in CATEGORIES.items():
    _colour_to_slug[hex_c] = slug

# Known aliases
COLOR_ALIASES = {"EE0000": "FF0000"}
for alias, canonical in COLOR_ALIASES.items():
    if canonical in _colour_to_slug:
        _colour_to_slug[alias] = _colour_to_slug[canonical]


def lookup_category(hex_color):
    """Return (slug, canonical_name, type, sub_type, label) for a colour hex, or Nones."""
    slug = _colour_to_slug.get(hex_color)
    if slug is None:
        return None, None, None, None, None
    name, _, cat_type, sub_type, label = CATEGORIES[slug]
    return slug, name, cat_type, sub_type, label


def extract_method(description):
    """Extract the payment method from the first line of the description.

    Bank statements always start with the operation type on the first line:
    PAIEMENT PAR CARTE, PRELEVEMENT, VIREMENT EN VOTRE FAVEUR, etc.
    """
    first_line = description.split("\n")[0].strip()
    return first_line


def main(workbook_path=None):
    ensure_dirs()
    wb_path = workbook_path or WB_PATH
    if not os.path.exists(wb_path):
        print(f"ERROR: Workbook not found at {wb_path}")
        raise SystemExit(1)
    wb = load_workbook(wb_path, keep_vba=True, data_only=True)
    theme_colors = get_theme_colors(wb)
    ws = wb["RELEVE CCHQ"]

    rows_out = []
    unmatched = set()
    skipped = 0

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=4, values_only=False):
        date_cell, lib_cell, debit_cell, credit_cell = row
        if lib_cell.value is None:
            skipped += 1
            continue

        hex_c = resolve_color(lib_cell, theme_colors)
        slug, cat_name, cat_type, sub_type, label = lookup_category(hex_c) if hex_c else (None, None, None, None, None)

        if hex_c and not slug:
            unmatched.add(hex_c)

        # Format date as ISO
        date_val = date_cell.value
        if hasattr(date_val, "strftime"):
            date_str = date_val.strftime("%Y-%m-%d")
        else:
            date_str = str(date_val) if date_val else ""

        # Amount: debit is negative, credit is positive
        debit = debit_cell.value or 0
        credit = credit_cell.value or 0
        amount = round(credit - debit, 2) if (credit or debit) else 0

        desc = str(lib_cell.value).strip()
        method = extract_method(desc)

        rows_out.append({
            "date": date_str,
            "description": desc,
            "method": method,
            "debit": round(debit, 2) if debit else "",
            "credit": round(credit, 2) if credit else "",
            "amount": amount,
            "colour_hex": hex_c or "",
            "category_slug": slug or "",
            "category_name": cat_name or "",
            "type": cat_type or "",
            "sub_type": sub_type or "",
            "label": label or "",
        })

    # Write CSV
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    fieldnames = ["date", "description", "method", "debit", "credit", "amount",
                  "colour_hex", "category_slug", "category_name", "type", "sub_type", "label"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)

    # Report
    categorized = sum(1 for r in rows_out if r["category_slug"])
    uncategorized = sum(1 for r in rows_out if not r["category_slug"])
    print(f"Exported {len(rows_out)} transactions to {OUT_CSV}")
    print(f"  Categorized:   {categorized}")
    print(f"  Uncategorized: {uncategorized}")
    print(f"  Skipped empty: {skipped}")
    if unmatched:
        print(f"  Unmatched colors: {sorted(unmatched)}")

    # Quick stats
    by_type = {}
    for r in rows_out:
        t = r["type"] or "uncategorized"
        by_type[t] = by_type.get(t, 0) + 1
    print("\nBreakdown by type:")
    for t, count in sorted(by_type.items()):
        print(f"  {t}: {count}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Export transactions from workbook to CSV")
    parser.add_argument("--workbook", "-w", help="Path to .xls/.xlsm workbook (default: auto-detect)")
    args = parser.parse_args()
    main(workbook_path=args.workbook)

"""Build normalized data/foods_bedca.json from bedca-database-main/output/."""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BEDCA_OUT = ROOT / "bedca-database-main" / "output"
TARGET = ROOT / "data" / "foods_bedca.json"

# Mapping from BEDCA eur_name -> (section, key)
MACRO_MAP: dict[str, str] = {
    "ENERC": "kcal",
    "PROT": "prot",
    "CHO": "cho",
    "FAT": "fat",
    "FIBT": "fibt",
    "WATER": "water",
    "ALC": "alc",
    "FASAT": "fasat",
    "FAMS": "fams",
    "FAPU": "fapu",
    "CHORL": "chorl",
    "SUGAR": "sugar",
    "STARCH": "starch",
}

VITAMIN_MAP: dict[str, str] = {
    "VITA": "vita",
    "VITC": "vitc",
    "VITD": "vitd",
    "VITE": "vite",
    "THIA": "thia",
    "RIBF": "ribf",
    "NIAEQ": "niaeq",
    "VITB6": "vitb6",
    "FOL": "fol",
    "VITB12": "vitb12",
    "PANTAC": "pantac",
    "BIOT": "biot",
}

MINERAL_MAP: dict[str, str] = {
    "CA": "ca",
    "FE": "fe",
    "K": "k",
    "MG": "mg",
    "NA": "na",
    "P": "p",
    "ZN": "zn",
    "SE": "se",
    "ID": "id",
    "CU": "cu",
}

EXTRA_MAP: dict[str, str] = {
    "F20:5": "epa",
    "F22:6N3": "dha",
}

NUTRIENTS_META: list[dict[str, Any]] = [
    # 10 main vitamins (>80% coverage in BEDCA)
    {"key": "vita", "eur_name": "VITA", "label": "Vitamina A", "group": "vitamina", "unit": "µg", "sport_key": False, "dri": {"hombre": 750, "mujer": 650}, "tracked_daily": True},
    {"key": "vitc", "eur_name": "VITC", "label": "Vitamina C", "group": "vitamina", "unit": "mg", "sport_key": True, "dri": {"hombre": 110, "mujer": 95}, "tracked_daily": True},
    {"key": "vitd", "eur_name": "VITD", "label": "Vitamina D", "group": "vitamina", "unit": "µg", "sport_key": True, "dri": {"hombre": 15, "mujer": 15}, "tracked_daily": True},
    {"key": "vite", "eur_name": "VITE", "label": "Vitamina E", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 13, "mujer": 11}, "tracked_daily": True},
    {"key": "thia", "eur_name": "THIA", "label": "Tiamina (B1)", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 1.2, "mujer": 1.0}, "tracked_daily": True},
    {"key": "ribf", "eur_name": "RIBF", "label": "Riboflavina (B2)", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 1.6, "mujer": 1.6}, "tracked_daily": True},
    {"key": "niaeq", "eur_name": "NIAEQ", "label": "Niacina (B3)", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 16, "mujer": 14}, "tracked_daily": True},
    {"key": "vitb6", "eur_name": "VITB6", "label": "Vitamina B6", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 1.7, "mujer": 1.6}, "tracked_daily": True},
    {"key": "fol", "eur_name": "FOL", "label": "Folato (B9)", "group": "vitamina", "unit": "µg", "sport_key": True, "dri": {"hombre": 330, "mujer": 330}, "tracked_daily": True},
    {"key": "vitb12", "eur_name": "VITB12", "label": "Vitamina B12", "group": "vitamina", "unit": "µg", "sport_key": True, "dri": {"hombre": 4.0, "mujer": 4.0}, "tracked_daily": True},
    # 9 main minerals (>80% coverage in BEDCA)
    {"key": "ca", "eur_name": "CA", "label": "Calcio", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 950, "mujer": 950}, "tracked_daily": True},
    {"key": "fe", "eur_name": "FE", "label": "Hierro", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 11, "mujer": 16}, "tracked_daily": True},
    {"key": "k", "eur_name": "K", "label": "Potasio", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 3500, "mujer": 3500}, "tracked_daily": True},
    {"key": "mg", "eur_name": "MG", "label": "Magnesio", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 350, "mujer": 300}, "tracked_daily": True},
    {"key": "na", "eur_name": "NA", "label": "Sodio", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 2000, "mujer": 2000}, "tracked_daily": True},
    {"key": "p", "eur_name": "P", "label": "Fósforo", "group": "mineral", "unit": "mg", "sport_key": False, "dri": {"hombre": 550, "mujer": 550}, "tracked_daily": True},
    {"key": "zn", "eur_name": "ZN", "label": "Zinc", "group": "mineral", "unit": "mg", "sport_key": True, "dri": {"hombre": 11, "mujer": 8}, "tracked_daily": True},
    {"key": "se", "eur_name": "SE", "label": "Selenio", "group": "mineral", "unit": "µg", "sport_key": False, "dri": {"hombre": 70, "mujer": 70}, "tracked_daily": True},
    {"key": "id", "eur_name": "ID", "label": "Yodo", "group": "mineral", "unit": "µg", "sport_key": False, "dri": {"hombre": 150, "mujer": 150}, "tracked_daily": True},
    # Optional / low-coverage micronutrients (shown only in food detail when available)
    {"key": "pantac", "eur_name": "PANTAC", "label": "Ácido pantoténico (B5)", "group": "vitamina", "unit": "mg", "sport_key": False, "dri": {"hombre": 5, "mujer": 5}, "tracked_daily": False},
    {"key": "biot", "eur_name": "BIOT", "label": "Biotina (B7)", "group": "vitamina", "unit": "µg", "sport_key": False, "dri": {"hombre": 40, "mujer": 40}, "tracked_daily": False},
    {"key": "cu", "eur_name": "CU", "label": "Cobre", "group": "mineral", "unit": "mg", "sport_key": False, "dri": {"hombre": 1.6, "mujer": 1.3}, "tracked_daily": False},
    {"key": "epa", "eur_name": "F20:5", "label": "Omega-3 EPA", "group": "extra", "unit": "g", "sport_key": False, "dri": None, "tracked_daily": False},
    {"key": "dha", "eur_name": "F22:6N3", "label": "Omega-3 DHA", "group": "extra", "unit": "g", "sport_key": False, "dri": None, "tracked_daily": False},
]


def normalize_value(eur_name: str, raw_val: str, v_unit: str, moex: str) -> float | None:
    s = raw_val.strip()
    if not s:
        return None
    try:
        val = float(s)
    except ValueError:
        return None

    # Method of expression normalization: WKG means per kg edible portion -> divide by 10 for per 100 g
    if moex == "WKG":
        val = val / 10.0

    # Unit normalization
    if eur_name == "ENERC":
        if v_unit == "kJ":
            val = val / 4.184
        elif v_unit == "kcal":
            pass
        else:
            raise ValueError(f"Unexpected ENERC unit: {v_unit}")
        return round(val, 1)

    if eur_name in ("CHO", "FIBT", "WATER"):
        if v_unit == "mg":
            val = val / 1000.0
        elif v_unit != "g":
            raise ValueError(f"Unexpected {eur_name} unit: {v_unit}")

    if eur_name == "BIOT":
        if v_unit == "mg":
            val = val * 1000.0
        elif v_unit != "ug":
            raise ValueError(f"Unexpected BIOT unit: {v_unit}")

    if eur_name in ("FAMS", "FAPU") and moex not in ("W", "VM"):
        raise ValueError(f"Unexpected {eur_name} moex: {moex}")

    return round(val, 2)


def main() -> int:
    foods_meta: dict[int, dict[str, Any]] = {}
    with open(BEDCA_OUT / "bedca_foods.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            fid = int(row["f_id"])
            ep_raw = row.get("edible_portion", "").strip()
            try:
                ep = round(float(ep_raw), 2) if ep_raw else 1.0
            except ValueError:
                ep = 1.0
            foods_meta[fid] = {
                "id": fid,
                "name": row["f_ori_name"].strip(),
                "en": row["f_eng_name"].strip(),
                "ep": ep,
                "m": {},
                "v": {},
                "min": {},
                "extra": {},
            }

    wkg_adjusted = 0
    kj_converted = 0
    kcal_kept = 0
    unit_fixed = 0
    coverage: dict[str, int] = defaultdict(int)

    with open(BEDCA_OUT / "bedca_foodvalues.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            fid = int(row["f_id"])
            if fid not in foods_meta:
                continue
            eur = row["eur_name"].strip()
            v_unit = row["v_unit"].strip()
            moex = row["moex"].strip()
            val = normalize_value(eur, row["best_location"], v_unit, moex)
            if val is None:
                continue

            if moex == "WKG":
                wkg_adjusted += 1
            if eur == "ENERC":
                if v_unit == "kJ":
                    kj_converted += 1
                elif v_unit == "kcal":
                    kcal_kept += 1
            if (eur in ("CHO", "FIBT", "WATER") and v_unit == "mg") or (eur == "BIOT" and v_unit == "mg"):
                unit_fixed += 1

            item = foods_meta[fid]
            if eur in MACRO_MAP:
                key = MACRO_MAP[eur]
                item["m"][key] = val
                coverage[key] += 1
            elif eur in VITAMIN_MAP:
                key = VITAMIN_MAP[eur]
                item["v"][key] = val
                coverage[key] += 1
            elif eur in MINERAL_MAP:
                key = MINERAL_MAP[eur]
                item["min"][key] = val
                coverage[key] += 1
            elif eur in EXTRA_MAP:
                key = EXTRA_MAP[eur]
                item["extra"][key] = val
                coverage[key] += 1

    foods_list = []
    for fid in sorted(foods_meta.keys()):
        item = foods_meta[fid]
        if not item["extra"]:
            del item["extra"]
        foods_list.append(item)

    # Sort alphabetically by Spanish name for clean UI browsing
    foods_list.sort(key=lambda x: x["name"].lower())

    by_id = {x["id"]: x for x in foods_list}

    # Verification assertions specified in plan
    assert len(foods_list) == 957, f"Expected 957 foods, got {len(foods_list)}"
    q693 = by_id[693]
    assert 770 <= q693["min"]["ca"] <= 790, f"Queso Cantabria CA unexpected: {q693['min'].get('ca')}"
    assert 545 <= q693["min"]["na"] <= 565, f"Queso Cantabria NA unexpected: {q693['min'].get('na')}"
    g2191 = by_id[2191]
    assert 130 <= g2191["m"]["kcal"] <= 136, f"Garbanzo conserva kcal unexpected: {g2191['m'].get('kcal')}"
    b680 = by_id[680]
    assert 288 <= b680["m"]["kcal"] <= 293, f"Bacon ahumado kcal unexpected: {b680['m'].get('kcal')}"

    payload = {
        "schema_version": "1.0",
        "source": "AESAN/BEDCA v1.0 (2010)",
        "attribution": "Fuente: AESAN/BEDCA Base de Datos Española de Composición de Alimentos v1.0 (2010)",
        "expression": "por 100 g de porción comestible",
        "total_foods": len(foods_list),
        "nutrients_meta": NUTRIENTS_META,
        "foods": foods_list,
    }

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    size_kb = TARGET.stat().st_size / 1024
    print(f"Wrote {TARGET} ({size_kb:.1f} KB)")
    print(f"Foods: {len(foods_list)} | WKG->100g adjusted: {wkg_adjusted} | kJ->kcal: {kj_converted} | kcal kept: {kcal_kept} | unit mg/g fixed: {unit_fixed}")
    print(f"Checks passed: #693 ca={q693['min']['ca']} na={q693['min']['na']} | #2191 kcal={g2191['m']['kcal']} | #680 kcal={b680['m']['kcal']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

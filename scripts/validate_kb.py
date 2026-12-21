"""Validate integrity of data/, docs/, and raw/ knowledge base."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
RAW = ROOT / "raw"

errors: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)
        print(f"[FAIL] {msg}")
    else:
        print(f"[OK]   {msg}")


def collect_exercise_ids(obj: Any, found: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "exercise_id" and isinstance(v, str):
                found.add(v)
            elif k == "alternates_weekly_with" and isinstance(v, str):
                found.add(v)
            elif k == "pair" and isinstance(v, list):
                for item in v:
                    if isinstance(item, str):
                        found.add(item)
            elif k == "alternating_single_exercise" and isinstance(v, list):
                for item in v:
                    if isinstance(item, str):
                        found.add(item)
            elif k == "lagging_zone_exercise_suggestions" and isinstance(v, dict):
                for lst in v.values():
                    if isinstance(lst, list):
                        for item in lst:
                            if isinstance(item, str):
                                found.add(item)
            elif k == "novice_to_intermediate_1rm_ratios" and isinstance(v, dict):
                for eid in v.keys():
                    found.add(eid)
            elif k == "exercises" and isinstance(v, list) and all(isinstance(x, str) for x in v):
                for eid in v:
                    found.add(eid)
            else:
                collect_exercise_ids(v, found)
    elif isinstance(obj, list):
        for item in obj:
            collect_exercise_ids(item, found)


def collect_image_refs(obj: Any, found: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in {"image_ref", "images", "source_images", "reference_images"}:
                if isinstance(v, str):
                    found.add(v)
                elif isinstance(v, list):
                    for x in v:
                        if isinstance(x, str):
                            found.add(x)
                elif isinstance(v, dict):
                    for x in v.values():
                        if isinstance(x, str):
                            found.add(x)
            else:
                collect_image_refs(v, found)
    elif isinstance(obj, list):
        for item in obj:
            collect_image_refs(item, found)


def main() -> int:
    # 1. All JSON files parse as valid UTF-8
    json_files = sorted(DATA.rglob("*.json"))
    check(len(json_files) == 6, f"Expected 6 JSON files in data/, found {len(json_files)}")
    parsed: dict[str, Any] = {}
    for jf in json_files:
        try:
            parsed[jf.relative_to(ROOT).as_posix()] = json.loads(jf.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"Invalid JSON {jf}: {e}")
            print(f"[FAIL] Invalid JSON {jf}: {e}")
    check(len(parsed) == len(json_files), "All data/**/*.json files are valid UTF-8 JSON")

    # 2. Exercises catalog
    ex_data = parsed["data/exercises.json"]
    ex_list = ex_data["exercises"]
    ex_ids = {e["id"] for e in ex_list}
    check(len(ex_ids) == len(ex_list), f"All {len(ex_list)} exercise IDs are unique")

    # 3. Referenced exercise IDs exist
    for pkey in ["data/programs/barra_libre.json", "data/programs/efecto_kettlebell.json"]:
        refs: set[str] = set()
        collect_exercise_ids(parsed[pkey], refs)
        missing = sorted(refs - ex_ids)
        check(not missing, f"{pkey}: all {len(refs)} referenced exercise_ids exist (missing: {missing})")

    # 4. Image refs inside JSONs exist
    json_imgs: set[str] = set()
    for pval in parsed.values():
        collect_image_refs(pval, json_imgs)
    missing_json_imgs = sorted(p for p in json_imgs if not (ROOT / p).exists())
    check(not missing_json_imgs, f"All {len(json_imgs)} image paths in data/*.json exist (missing: {missing_json_imgs[:10]})")

    # 5. Markdown links and images inside docs/*.md exist
    md_files = sorted(DOCS.glob("*.md"))
    check(len(md_files) == 6, f"Expected 6 markdown files in docs/, found {len(md_files)}")
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    broken_links: list[str] = []
    total_links = 0
    for mf in md_files:
        txt = mf.read_text(encoding="utf-8")
        for m in link_re.finditer(txt):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "#")):
                continue
            target_path = (mf.parent / target.split("#")[0]).resolve()
            total_links += 1
            if not target_path.exists():
                broken_links.append(f"{mf.name} -> {target}")
    check(not broken_links, f"All {total_links} local links/images in docs/*.md exist (broken: {broken_links[:10]})")

    # 6. Coverage checks
    bl = parsed["data/programs/barra_libre.json"]
    check(len(bl["phases"]) == 4, f"barra_libre.json has 4 phases (found {len(bl['phases'])})")
    check("texas_method" in bl and len(bl["texas_method"]["days"]) == 3, "barra_libre.json has texas_method (3 days)")
    check("strength_standards" in bl and len(bl["strength_standards"]["novice_to_intermediate_1rm_ratios"]) == 4, "barra_libre.json has 4 strength standards")
    check("rite_of_passage" in bl, "barra_libre.json has rite_of_passage")

    kb = parsed["data/programs/efecto_kettlebell.json"]
    total_days = sum(len(w["days"]) for w in kb["weeks"])
    check(len(kb["weeks"]) == 10, f"efecto_kettlebell.json has 10 weeks (found {len(kb['weeks'])})")
    check(total_days == 40, f"efecto_kettlebell.json has 40 days (found {total_days})")
    check(len(kb["fire_tests"]) == 3, f"efecto_kettlebell.json has 3 fire_tests (found {len(kb['fire_tests'])})")

    nut = parsed["data/nutrition.json"]
    for req_key in ["food_groups", "plan_r", "plan_rx", "lean_bulk", "plan_r28", "barra_libre_nutrition_cycles", "intermittent_fasting", "supplements", "special_cases"]:
        check(req_key in nut, f"nutrition.json contains '{req_key}'")
    check(len(nut["food_groups"]) == 9, f"nutrition.json has 9 food groups (found {len(nut['food_groups'])})")
    check(len(nut["plan_r"]["daily_habits"]) == 7, "nutrition.json has 7 daily habits")

    bt = parsed["data/body_tracking.json"]
    for req_key in ["metrics", "body_fat_estimation_methods", "divine_proportions", "diary_schemas"]:
        check(req_key in bt, f"body_tracking.json contains '{req_key}'")
    check(len(bt["divine_proportions"]["ratios"]) == 6, "body_tracking.json has 6 divine proportion ratios")
    check(len(bt["diary_schemas"]) == 7, f"body_tracking.json has 7 diary schemas (found {len(bt['diary_schemas'])})")

    bedca = parsed["data/foods_bedca.json"]
    check(bedca["total_foods"] == 957 and len(bedca["foods"]) == 957, f"foods_bedca.json has 957 foods (found {len(bedca['foods'])})")
    tracked_meta = [m for m in bedca["nutrients_meta"] if m.get("tracked_daily")]
    check(len(tracked_meta) == 19, f"foods_bedca.json tracks 19 daily micronutrients (found {len(tracked_meta)})")
    bedca_by_id = {f["id"]: f for f in bedca["foods"]}
    check(770 <= bedca_by_id[693]["min"]["ca"] <= 790, f"BEDCA #693 Queso Cantabria CA normalized (got {bedca_by_id[693]['min'].get('ca')})")
    check(130 <= bedca_by_id[2191]["m"]["kcal"] <= 136, f"BEDCA #2191 Garbanzo kcal kept (got {bedca_by_id[2191]['m'].get('kcal')})")
    check(288 <= bedca_by_id[680]["m"]["kcal"] <= 293, f"BEDCA #680 Bacon kJ->kcal converted (got {bedca_by_id[680]['m'].get('kcal')})")

    # 7. No residual _tmp_* files in raw/
    tmps = [p.relative_to(ROOT).as_posix() for p in RAW.rglob("_tmp_*")]
    check(not tmps, f"No residual _tmp_* files in raw/ (found: {tmps})")

    print("\n" + "=" * 50)
    if errors:
        print(f"VALIDATION FAILED with {len(errors)} error(s).")
        return 1
    print("VALIDATION PASSED — 0 errors, 0 broken links, 0 orphan IDs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

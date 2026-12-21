"""Sync structured JSON data and referenced media images into app/public/."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PUBLIC_DIR = ROOT / "app" / "public"
PUBLIC_DATA = PUBLIC_DIR / "data"
PUBLIC_MEDIA = PUBLIC_DIR / "media"

JSON_FILES = [
    "exercises.json",
    "nutrition.json",
    "body_tracking.json",
    "foods_bedca.json",
    "programs/barra_libre.json",
    "programs/efecto_kettlebell.json",
]


def collect_raw_images(obj: Any, out: set[str]) -> None:
    if isinstance(obj, str) and obj.startswith("raw/"):
        out.add(obj)
    elif isinstance(obj, list):
        for x in obj:
            collect_raw_images(x, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_raw_images(v, out)


def main() -> int:
    PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
    PUBLIC_MEDIA.mkdir(parents=True, exist_ok=True)

    # Copy JSON files
    total_json_bytes = 0
    for rel in JSON_FILES:
        src = DATA_DIR / rel
        if not src.exists():
            print(f"[FAIL] Missing data file: {src}")
            return 1
        dst = PUBLIC_DATA / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        total_json_bytes += dst.stat().st_size

    # Collect referenced images from exercises.json and nutrition.json
    img_refs: set[str] = set()
    for fname in ("exercises.json", "nutrition.json"):
        payload = json.loads((DATA_DIR / fname).read_text(encoding="utf-8"))
        collect_raw_images(payload, img_refs)

    # Clean old unreferenced media? Keep simple: rebuild target media folders
    copied = 0
    missing: list[str] = []
    total_img_bytes = 0
    for raw_rel in sorted(img_refs):
        src = ROOT / raw_rel
        if not src.exists():
            missing.append(raw_rel)
            continue
        # raw/<book>/images/<file> -> media/<book>/<file>
        parts = Path(raw_rel).parts
        if len(parts) >= 4 and parts[0] == "raw" and parts[2] == "images":
            dst = PUBLIC_MEDIA / parts[1] / parts[3]
        else:
            dst = PUBLIC_MEDIA / Path(*parts[1:])
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        total_img_bytes += dst.stat().st_size
        copied += 1

    if missing:
        print(f"[FAIL] Missing source images: {missing[:10]}")
        return 1

    print(f"Synced {len(JSON_FILES)} JSON files ({total_json_bytes / 1024:.1f} KB)")
    print(f"Synced {copied} referenced images ({total_img_bytes / (1024 * 1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Снимок метаданных рас (category, aliases, choices, subraces) из dnd5e-character-sheet
в self-contained scripts/race-sheet-meta.json.

Запуск:
  python scripts/extract-race-sheet-meta.py [путь к dnd5e-character-sheet]
"""
from __future__ import annotations

import copy
import glob
import json
import os
import sys

SHEET_SUBRACE_ID_MAP = {
    "human-standard": "standard-human",
    "human-variant": "variant-human",
    "dwarf-hill": "hill-dwarf",
    "dwarf-mountain": "mountain-dwarf",
    "dwarf-duergar": "duergar",
    "elf-high": "high-elf",
    "elf-wood": "wood-elf",
    "elf-drow": "drow",
    "elf-eladrin": "eladrin",
    "elf-sea": "sea-elf",
    "elf-shadar-kai": "shadar-kai",
    "halfling-lightfoot": "lightfoot-halfling",
    "halfling-stout": "stout-halfling",
    "halfling-ghostwise": "ghostwise-halfling",
    "dragonborn-chromatic": "chromatic-dragonborn",
    "dragonborn-metallic": "metallic-dragonborn",
    "dragonborn-gem": "gem-dragonborn",
    "gnome-rock": "rock-gnome",
    "gnome-forest": "forest-gnome",
    "gnome-deep": "deep-gnome",
    "tiefling-bloodline-asmodeus": "asmodeus",
    "tiefling-winged": "winged-tiefling",
    "tiefling-bloodline-mephistopheles": "mephistopheles",
    "tiefling-bloodline-levistus": "levistus",
    "aasimar-protector": "protector-aasimar",
    "aasimar-scourge": "scourge-aasimar",
    "aasimar-fallen": "fallen-aasimar",
    "genasi-air": "air-genasi",
    "genasi-earth": "earth-genasi",
    "genasi-fire": "fire-genasi",
    "genasi-water": "water-genasi",
    "gith-githyanki": "githyanki",
    "gith-githzerai": "githzerai",
    "shifter-beasthide": "beasthide",
    "shifter-longtooth": "longtooth",
    "shifter-swiftstride": "swiftstride",
    "shifter-wildhunt": "wildhunt",
}


def merge_choices(dst: dict, src: dict | None) -> dict:
    if not src:
        return dst
    out = copy.deepcopy(dst)
    for k, v in src.items():
        if k not in out:
            out[k] = copy.deepcopy(v)
    return out


def extract_meta(sheet_root: str) -> dict:
    pattern = os.path.join(sheet_root, "src", "data", "compendium", "races", "*.ts")
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"Не найдены файлы рас в {pattern}")

    races_meta: dict[str, dict] = {}
    subraces_meta: dict[str, dict] = {}
    scourgeborne_meta: dict | None = None

    def ensure_race(rid: str) -> dict:
        return races_meta.setdefault(
            rid,
            {"category": None, "aliases": [], "choices": {}, "subraces": {}},
        )

    for path in files:
        if path.endswith(("index.ts", "types.ts")):
            continue
        text = open(path, encoding="utf-8").read()
        i = text.index("= [") + 2
        j = text.rindex("];") + 1
        rows = json.loads(text[i:j])

        for r in rows:
            src = (r.get("source") or "").lower()
            if "homebrew" in src:
                continue

            raw_id = r["id"]
            if raw_id == "scourgeborne":
                scourgeborne_meta = copy.deepcopy(r)
                continue

            is_mpmm = src == "mpmm"
            if is_mpmm and not raw_id.endswith("-mpmm"):
                rid = "yuan-ti-mpmm" if raw_id == "yuan-ti" else f"{raw_id}-mpmm"
            else:
                rid = raw_id

            entry = ensure_race(rid)
            if r.get("category") and not entry["category"]:
                entry["category"] = r["category"]

            alias_set = set(entry["aliases"])
            for val in (raw_id, r.get("name"), r.get("nameEn"), *(r.get("aliases") or [])):
                if val:
                    alias_set.add(val)
            entry["aliases"] = sorted(alias_set)

            entry["choices"] = merge_choices(entry["choices"], r.get("choices"))

            # Legacy Changeling (RLW) shares the same 2-skill choice as early multiverse Changeling entry
            if raw_id == "changeling" and r.get("choices"):
                leg_entry = ensure_race("changeling")
                leg_entry["choices"] = merge_choices(leg_entry["choices"], r.get("choices"))

            for sr in r.get("subraces") or []:
                raw_sid = sr["id"]
                if raw_sid == "warforged-":
                    continue
                sid = SHEET_SUBRACE_ID_MAP.get(raw_sid, raw_sid)
                sr_vals = sorted({v for v in (raw_sid, sr.get("name"), sr.get("nameEn")) if v})

                for container in (entry["subraces"], subraces_meta):
                    sub_entry = container.setdefault(sid, {"aliases": [], "choices": {}})
                    sub_entry["aliases"] = sorted(set(sub_entry["aliases"]) | set(sr_vals))
                    sub_entry["choices"] = merge_choices(sub_entry["choices"], sr.get("choices"))

    # Убираем пустые поля для компактности
    for rid, item in races_meta.items():
        if not item["choices"]:
            item.pop("choices", None)
        if not item["subraces"]:
            item.pop("subraces", None)
        else:
            for sid, sub in item["subraces"].items():
                if not sub["choices"]:
                    sub.pop("choices", None)

    for sid, sub in subraces_meta.items():
        if not sub["choices"]:
            sub.pop("choices", None)

    result: dict = {"races": races_meta, "subraces": subraces_meta}
    if scourgeborne_meta is not None:
        result["scourgeborne"] = scourgeborne_meta
    return result


def main() -> None:
    sheet_root = sys.argv[1] if len(sys.argv) > 1 else os.path.join("..", "dnd5e-character-sheet")
    meta = extract_meta(sheet_root)
    out_path = os.path.join(os.path.dirname(__file__), "race-sheet-meta.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"Сохранено в {out_path}: рас={len(meta['races'])}, подрас={len(meta['subraces'])}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Собирает данные оружия, предметов, доспехов и зелий для dnd-shared.

Источники:
- dnd5e-character-sheet/src/data/dnd-weapons.ts (37 оружий PHB)
- dnd5e-character-sheet/src/data/compendium/items.ts (доспехи, щиты, снаряжение, инструменты, магия, базовые зелья)
- dnd5e-character-sheet/src/data/compendium/potions-data.ts (типизированные зелья Healing/Buff/Utility)
- ai_master_n_battle/src/lib/combat/srd/data/equipment.json (37 SRD-оружий мастера)

Выход:
- data/weapons.json
- data/weapons-core.json
- data/items-core.json
- data/potions-core.json

Запуск:
  python scripts/build-items.py [путь к dnd5e-character-sheet] [путь к ai_master_n_battle]
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def norm_en(name: str) -> str:
    tokens = re.sub(r"[^a-z0-9\s]", " ", name.lower()).split()
    return " ".join(sorted(tokens))


def extract_sheet_data(sheet_root: Path) -> dict:
    node_script = r"""
const fs = require("fs");
const path = require("path");
const root = process.argv[1];

function extractDecl(relPath, name, openChar, closeChar, prelude = "") {
  const src = fs.readFileSync(path.join(root, relPath), "utf8");
  const marker = "export const " + name;
  const start = src.indexOf(marker);
  if (start === -1) throw new Error(`Missing ${name} in ${relPath}`);
  const eqIdx = src.indexOf("= " + openChar, start);
  if (eqIdx === -1) throw new Error(`Missing assignment for ${name} in ${relPath}`);
  const bodyStart = eqIdx + 2;
  const endToken = "\n" + closeChar + ";";
  const endIdx = src.indexOf(endToken, bodyStart);
  if (endIdx === -1) throw new Error(`Missing end of ${name} in ${relPath}`);
  const expr = src.slice(bodyStart, endIdx + 2);
  return eval(`(() => { ${prelude}; return (${expr}); })()`);
}

const potionPrelude = `
  class HealingPotion { constructor(cfg) { return { kind: "healing", ...cfg }; } }
  class BuffPotion { constructor(cfg) { return { kind: "buff", ...cfg }; } }
  class UtilityPotion { constructor(cfg) { return { kind: "utility", ...cfg }; } }
`;

const out = {
  weapons: extractDecl("src/data/dnd-weapons.ts", "DND_WEAPONS", "[", "]"),
  items: extractDecl(
    "src/data/compendium/items.ts",
    "DND_COMPENDIUM_ITEMS",
    "[",
    "]",
    "const DND_WEAPON_COMPENDIUM_ITEMS = [];"
  ),
  potions: extractDecl(
    "src/data/compendium/potions-data.ts",
    "OFFICIAL_POTIONS",
    "[",
    "]",
    potionPrelude
  ),
};
process.stdout.write(JSON.stringify(out));
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(sheet_root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(res.stdout)


def pair_weapons(sheet_weapons: list[dict], master_weapons: list[dict]) -> list[dict]:
    if len(sheet_weapons) != 37:
        raise RuntimeError(f"Expected 37 sheet weapons, got {len(sheet_weapons)}")
    if len(master_weapons) != 37:
        raise RuntimeError(f"Expected 37 master weapons, got {len(master_weapons)}")

    by_norm_en: dict[str, tuple[int, dict]] = {}
    for idx, equip in enumerate(master_weapons):
        key = norm_en(equip["nameEn"])
        if key in by_norm_en:
            raise RuntimeError(f"Duplicate normalized nameEn in equipment.json: {key}")
        by_norm_en[key] = (idx, equip)

    paired: list[dict] = []
    matched_orders: set[int] = set()
    for w in sheet_weapons:
        key = norm_en(w.get("nameEn", ""))
        if key not in by_norm_en:
            raise RuntimeError(f"No equipment.json match for sheet weapon: {w['name']} ({w.get('nameEn')})")
        order_idx, equip = by_norm_en[key]
        matched_orders.add(order_idx)

        combat = {
            "kind": equip["kind"],
            "attackBonus": equip["attackBonus"],
            "damage": equip["damage"],
            "rangeNormal": equip["rangeNormal"],
            **({"rangeLong": equip["rangeLong"]} if "rangeLong" in equip else {}),
            "finesse": equip["finesse"],
            "versatile": equip["versatile"],
            "actionCost": equip["actionCost"],
            "category": equip["category"],
            **({"cost": equip["cost"]} if "cost" in equip else {}),
            **({"weight": equip["weight"]} if "weight" in equip else {}),
            "description": equip["description"],
        }
        master_record = {**equip, "order": order_idx}

        entry = copy.deepcopy(w)
        entry["combat"] = combat
        entry["masterRecord"] = master_record
        paired.append(entry)

    if len(matched_orders) != len(master_weapons):
        raise RuntimeError(f"Unpaired equipment.json records: {len(master_weapons) - len(matched_orders)}")

    return paired


def strip_combat_and_master(weapons: list[dict]) -> list[dict]:
    core = copy.deepcopy(weapons)
    for w in core:
        w.pop("combat", None)
        w.pop("combatSource", None)
        w.pop("masterRecord", None)
        w.pop("monsters", None)
    return core


def verify_no_forbidden_core_keys(obj, ctx: str = "root") -> None:
    forbidden = {"combat", "combatSource", "masterRecord", "monsters"}
    if isinstance(obj, list):
        for idx, item in enumerate(obj):
            verify_no_forbidden_core_keys(item, f"{ctx}[{idx}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in forbidden:
                raise RuntimeError(f"Forbidden key '{k}' in {ctx}")
            verify_no_forbidden_core_keys(v, f"{ctx}.{k}")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sheet_root = Path(args[0]) if len(args) >= 1 else ROOT.parent / "dnd5e-character-sheet"
    master_root = Path(args[1]) if len(args) >= 2 else ROOT.parent / "ai_master_n_battle"

    if not sheet_root.is_dir():
        raise SystemExit(f"Не найдена папка dnd5e-character-sheet: {sheet_root}")
    equip_path = master_root / "src" / "lib" / "combat" / "srd" / "data" / "equipment.json"
    if not equip_path.is_file():
        raise SystemExit(f"Не найден файл equipment.json: {equip_path}")

    sheet_data = extract_sheet_data(sheet_root)
    master_weapons = json.loads(equip_path.read_text(encoding="utf-8"))

    weapons = pair_weapons(sheet_data["weapons"], master_weapons)
    weapons_core = strip_combat_and_master(weapons)
    items_core = sheet_data["items"]
    potions_core = sheet_data["potions"]

    verify_no_forbidden_core_keys(weapons_core, "weapons-core")
    verify_no_forbidden_core_keys(items_core, "items-core")
    verify_no_forbidden_core_keys(potions_core, "potions-core")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "weapons.json").write_text(
        json.dumps(weapons, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "weapons-core.json").write_text(
        json.dumps(weapons_core, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "items-core.json").write_text(
        json.dumps(items_core, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "potions-core.json").write_text(
        json.dumps(potions_core, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )

    print(
        f"Built {len(weapons)} weapons, {len(items_core)} core items, {len(potions_core)} potions"
    )


if __name__ == "__main__":
    main()

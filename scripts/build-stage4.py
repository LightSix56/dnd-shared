#!/usr/bin/env python3
"""Собирает данные Stage 4 для dnd-shared:
- data/feats-core.json (черты и базовые классовые умения)
- data/backgrounds-core.json (предыстории)
- data/homebrew-traits.json (ALTERNATE_BARBARIAN_TRAITS)
- data/conditions.json (15 состояний PHB/SRD)
- data/monsters.json (монстры SRD)

Запуск:
  python scripts/build-stage4.py [путь к dnd5e-character-sheet] [путь к ai_master_n_battle]
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FORBIDDEN_CORE_KEYS = {"combat", "combatSource", "masterRecord", "monsters"}


def verify_no_forbidden_core_keys(obj, ctx: str = "root") -> None:
    if isinstance(obj, list):
        for idx, item in enumerate(obj):
            verify_no_forbidden_core_keys(item, f"{ctx}[{idx}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_CORE_KEYS:
                raise RuntimeError(f"Forbidden key '{k}' in {ctx}")
            verify_no_forbidden_core_keys(v, f"{ctx}.{k}")


def extract_sheet_data(sheet_root: Path) -> dict:
    node_script = r"""
const fs = require("fs");
const path = require("path");
const root = process.argv[1];

function extractArray(relPath, name) {
  const src = fs.readFileSync(path.join(root, relPath), "utf8");
  const marker = "export const " + name;
  const start = src.indexOf(marker);
  if (start === -1) throw new Error(`Missing ${name} in ${relPath}`);
  const eqIdx = src.indexOf("= [", start);
  if (eqIdx === -1) throw new Error(`Missing array assignment for ${name} in ${relPath}`);
  const bodyStart = eqIdx + 2;
  const endIdx = src.indexOf("\n];", bodyStart);
  if (endIdx === -1) throw new Error(`Missing closing '];' for ${name} in ${relPath}`);
  const expr = src.slice(bodyStart, endIdx + 2);
  return eval(`(${expr})`);
}

const out = {
  feats: extractArray("src/data/compendium/feats.ts", "DND_COMPENDIUM_FEATS"),
  backgrounds: extractArray("src/data/compendium/backgrounds.ts", "DND_COMPENDIUM_BACKGROUNDS"),
  homebrewTraits: extractArray("src/data/dnd-traits.ts", "ALTERNATE_BARBARIAN_TRAITS"),
  conditions: extractArray("src/lib/dnd-types.ts", "DND_CONDITIONS"),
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


def pair_conditions(sheet_conditions: list[dict], srd_conditions: list[dict]) -> list[dict]:
    if len(sheet_conditions) != 15:
        raise RuntimeError(f"Expected 15 sheet conditions, got {len(sheet_conditions)}")
    if len(srd_conditions) != 15:
        raise RuntimeError(f"Expected 15 SRD conditions, got {len(srd_conditions)}")

    by_id = {c["name"].strip().lower(): c for c in srd_conditions}
    paired: list[dict] = []
    matched: set[str] = set()
    for c in sheet_conditions:
        cid = c["id"].strip().lower()
        if cid not in by_id:
            raise RuntimeError(f"No SRD condition match for {cid}")
        srd = by_id[cid]
        matched.add(cid)
        paired.append(
            {
                "id": c["id"],
                "index": srd["index"],
                "name": c["name"],
                "nameEn": srd["name"],
                "description": c["description"],
                "rulesSummary": c["rulesSummary"],
                "desc": srd["desc"],
                "url": srd["url"],
            }
        )
    if len(matched) != 15:
        raise RuntimeError(f"Unpaired SRD conditions: {15 - len(matched)}")
    return paired


def main() -> None:
    sheet_root = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "dnd5e-character-sheet"
    master_root = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT.parent / "ai_master_n_battle"

    sheet = extract_sheet_data(sheet_root)
    srd_conditions = json.loads(
        (master_root / "src/lib/combat/srd/data/conditions.json").read_text(encoding="utf-8")
    )
    monsters = json.loads(
        (master_root / "src/lib/combat/srd/data/monsters.json").read_text(encoding="utf-8")
    )

    feats = sheet["feats"]
    backgrounds = sheet["backgrounds"]
    homebrew_traits = sheet["homebrewTraits"]
    conditions = pair_conditions(sheet["conditions"], srd_conditions)

    if len(feats) < 112:
        raise RuntimeError(f"Expected >= 112 feats, got {len(feats)}")
    if len(backgrounds) < 15:
        raise RuntimeError(f"Expected >= 15 backgrounds, got {len(backgrounds)}")
    if len(homebrew_traits) < 20:
        raise RuntimeError(f"Expected >= 20 homebrew traits, got {len(homebrew_traits)}")
    if len(monsters) < 320:
        raise RuntimeError(f"Expected >= 320 monsters, got {len(monsters)}")

    verify_no_forbidden_core_keys(feats, "feats-core")
    verify_no_forbidden_core_keys(backgrounds, "backgrounds-core")
    verify_no_forbidden_core_keys(homebrew_traits, "homebrew-traits")
    verify_no_forbidden_core_keys(conditions, "conditions")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "feats-core.json": feats,
        "backgrounds-core.json": backgrounds,
        "homebrew-traits.json": homebrew_traits,
        "conditions.json": conditions,
        "monsters.json": copy.deepcopy(monsters),
    }
    for filename, payload in outputs.items():
        (DATA_DIR / filename).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(
        f"Generated feats={len(feats)}, backgrounds={len(backgrounds)}, "
        f"homebrew_traits={len(homebrew_traits)}, conditions={len(conditions)}, monsters={len(monsters)}"
    )


if __name__ == "__main__":
    main()

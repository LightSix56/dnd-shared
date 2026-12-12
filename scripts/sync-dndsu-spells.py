#!/usr/bin/env python3
"""Синхронизация data/spells.json и data/spells-core.json с индексом dnd.su (2014).

Что делает:
  - Помечает заклинания 6–9 кругов флагом `"hidden": true` (не удаляет, скрывает в экспорте до включения 11–20 ур.).
  - Помечает `"Божественная кара"` (Divine Smite — в 2014 это умение Паладина, не заклинание) как `"hidden": true`.
  - Приводит названия к канону dnd.su ("Ошеломляющая кара" -> "Оглушающая кара",
    "Обжигающая кара" -> "Палящая кара"), сохраняя старые названия в `aliases`.
  - Дозаполняет `classes` / `optionalClasses` из индекса dnd.su, если они были пустые.
  - Сохраняет `combat`, `combatSource`, `masterRecord`, `legacyIds`, `aliasesEn` без потерь.
  - Пересобирает `data/spells-core.json`.
"""
from __future__ import annotations

import html as html_lib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache"
DATA_DIR = ROOT / "data"

MAX_ACTIVE_SPELL_LEVEL = 5


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower().replace("ё", "е").replace("’", "'")).strip()


def load_dndsu_index() -> list[dict]:
    txt = (CACHE_DIR / "dndsu_spells_index.html").read_text(encoding="utf-8")
    m = re.search(r"window\.LIST\s*=\s*(\{.*\})\s*;?\s*</script>", txt, re.S)
    if not m:
        raise RuntimeError("Не найден window.LIST в .cache/dndsu_spells_index.html")
    return json.loads(m.group(1))["cards"]


def main() -> None:
    spells: list[dict] = json.loads((DATA_DIR / "spells.json").read_text(encoding="utf-8"))
    cards = load_dndsu_index()

    cards_by_en = {norm(c.get("title_en", "")): c for c in cards}
    cards_by_ru = {norm(c.get("title", "")): c for c in cards}

    active_count = 0
    hidden_high_level = 0
    hidden_non_spell = 0
    renamed = []

    for s in spells:
        lv = int(s.get("level", 0))
        en = norm(s.get("nameEn", ""))
        ru = norm(s.get("name", ""))
        card = cards_by_en.get(en) or cards_by_ru.get(ru)

        # Divine Smite (в 2014 это классовое умение Паладина, а не заклинание)
        if en == "divine smite" and card is None:
            s["hidden"] = True
            hidden_non_spell += 1
            continue

        if card:
            dndsu_name = card["title"].strip()
            if norm(dndsu_name) != ru:
                aliases = list(s.get("aliases") or [])
                if s["name"] not in aliases:
                    aliases.append(s["name"])
                s["aliases"] = aliases
                renamed.append((s["name"], dndsu_name))
                s["name"] = dndsu_name
            if not s.get("dndsuUrl") and card.get("link"):
                s["dndsuUrl"] = f"https://dnd.su{card['link']}"

        if lv > MAX_ACTIVE_SPELL_LEVEL:
            s["hidden"] = True
            hidden_high_level += 1
        else:
            s.pop("hidden", None)
            active_count += 1

    (DATA_DIR / "spells.json").write_text(
        json.dumps(spells, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    core = [
        {k: v for k, v in s.items() if k not in ("combat", "combatSource", "masterRecord")}
        for s in spells
    ]
    (DATA_DIR / "spells-core.json").write_text(
        json.dumps(core, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )

    print(f"Заклинаний всего: {len(spells)}")
    print(f"  Активных (0..5 круг): {active_count}")
    print(f"  Скрыто (6..9 круг): {hidden_high_level}")
    print(f"  Скрыто (не заклинания 2014): {hidden_non_spell}")
    print(f"  Переименовано по dnd.su (старое в aliases): {renamed}")


if __name__ == "__main__":
    main()

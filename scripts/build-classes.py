#!/usr/bin/env python3
"""Собирает данные классов, подклассов, прогрессии, заклинаний подклассов и выборов колдуна.

Источники:
- dnd5e-character-sheet/src/data/compendium/{classes,class-progression,class-spells,warlock-choices}.ts
  (исключая хоумбрю alt-barbarian / «Альтернативный варвар»)
- data/fighter.json (подкласс Воина banneret / «Рыцарь Пурпурного дракона»)
- https://dnd.su/class/ (91-fighter, 105-wizard для graviturgy, 101-sorcerer для lunar-sorcery)

Выход:
- data/classes.json
- data/classes-core.json
- data/class-progression.json
- data/class-spells.json
- data/warlock-choices.json

Запуск:
  python scripts/build-classes.py [путь к dnd5e-character-sheet] [--refresh]
"""
from __future__ import annotations

import copy
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CACHE_DIR = ROOT / ".cache" / "dndsu_class"

OFFICIAL_CLASS_IDS = [
    "barbarian",
    "bard",
    "cleric",
    "druid",
    "fighter",
    "monk",
    "paladin",
    "ranger",
    "rogue",
    "sorcerer",
    "warlock",
    "wizard",
    "artificer",
]

OFFICIAL_CLASS_NAMES_RU = {
    "Варвар",
    "Бард",
    "Жрец",
    "Друид",
    "Воин",
    "Монах",
    "Паладин",
    "Следопыт",
    "Плут",
    "Чародей",
    "Колдун",
    "Волшебник",
    "Изобретатель",
}


def fetch_dndsu_class(slug: str, refresh: bool = False) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / f"{slug}.html"
    if not refresh and cache_path.exists() and cache_path.stat().st_size > 10_000:
        return cache_path.read_text(encoding="utf-8")

    url = f"https://dnd.su/class/{slug}/"
    last_err: Exception | None = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "text/html,application/xhtml+xml",
                    "Accept-Language": "ru-RU,ru;q=0.9",
                    "Connection": "close",
                },
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                html = resp.read().decode("utf-8", "replace")
            if len(html) < 10_000:
                raise RuntimeError(f"Unexpected short response ({len(html)} bytes) from {url}")
            cache_path.write_text(html, encoding="utf-8")
            return html
        except Exception as err:
            last_err = err
            time.sleep(2 + attempt * 2)

    raise RuntimeError(f"BLOCKED: Failed to fetch {url}: {last_err}")


def clean_ws(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\*{4}", "", text)
    text = re.sub(r"(\*\*[^*\n]+)\s+\.(\*\*)", r"\1.\2", text)
    text = re.sub(r"(\*\*[^*\n]+\*\*)([А-Яа-яЁёA-Za-z])", r"\1 \2", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def format_inline(node: Tag | NavigableString) -> str:
    if isinstance(node, NavigableString):
        return str(node)
    if node.name == "br":
        return "\n"
    if node.name in ("strong", "b"):
        inner = "".join(format_inline(c) for c in node.children).strip()
        return f"**{inner}**" if inner else ""
    return "".join(format_inline(c) for c in node.children)


def format_table(table: Tag) -> str:
    rows: list[list[str]] = []
    for tr in table.find_all("tr"):
        cells = [
            re.sub(r"\s+", " ", td.get_text(" ", strip=True).replace("\xa0", " ")).strip()
            for td in tr.find_all(["th", "td"])
        ]
        if any(cells):
            rows.append(cells)
    if not rows:
        return ""
    col_count = max(len(r) for r in rows)
    norm_rows = [r + [""] * (col_count - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm_rows[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for r in norm_rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def format_block(el: Tag) -> str:
    name = el.name
    if name in ("br", "script", "style"):
        return ""
    if name == "table":
        return format_table(el)
    if name in ("ul", "ol"):
        items = []
        for li in el.find_all("li", recursive=False):
            txt = clean_ws(format_inline(li))
            if txt:
                items.append(f"- {txt}")
        return "\n".join(items)
    if name == "h4":
        txt = clean_ws(el.get_text(" ", strip=True))
        return f"**{txt}**" if txt else ""
    return clean_ws(format_inline(el))


def normalize_feature_title(raw: str) -> str:
    txt = clean_ws(raw)
    if not txt:
        return txt
    # dnd.su sometimes uses ALL CAPS or Title Case for every word
    if txt.isupper():
        return txt[0].upper() + txt[1:].lower()
    words = txt.split(" ")
    if len(words) > 1 and all(w[:1].isupper() for w in words if w and w[0].isalpha()):
        # Keep first word capitalized, lowercase subsequent short/common words unless proper
        first = words[0]
        rest = [w.lower() for w in words[1:]]
        return " ".join([first, *rest])
    return txt


def parse_dndsu_intro(html: str, span_id: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    span = soup.find(id=span_id)
    if not span:
        raise RuntimeError(f"Could not find #{span_id} on dnd.su page")
    wrapper = span.parent.find_next_sibling("div", class_="hide-wrapper")
    if not wrapper:
        raise RuntimeError(f"Could not find hide-wrapper after #{span_id}")
    intro_parts: list[str] = []
    for child in wrapper.children:
        if not isinstance(child, Tag):
            continue
        if child.name in ("h3", "h4"):
            break
        if child.name == "p":
            raw_text = clean_ws(child.get_text(" ", strip=True))
            if raw_text.startswith("Источник:") or not raw_text:
                continue
            intro_parts.append(format_block(child))
    if not intro_parts:
        raise RuntimeError(f"Empty intro description for {span_id}")
    return clean_ws("\n\n".join(intro_parts))


def parse_dndsu_subclass(
    html: str,
    span_id: str,
    *,
    subclass_id: str,
    name: str,
    name_en: str,
    source: str,
    aliases: list[str] | None = None,
    stop_prefixes: tuple[str, ...] = (),
) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    span = soup.find(id=span_id)
    if not span:
        raise RuntimeError(f"Could not find #{span_id} on dnd.su page")
    h2 = span.parent
    wrapper = h2.find_next_sibling("div", class_="hide-wrapper")
    if not wrapper:
        raise RuntimeError(f"Could not find hide-wrapper after #{span_id}")

    intro_parts: list[str] = []
    features: list[dict] = []
    current_feature: dict | None = None
    expect_level_meta = False

    for child in wrapper.children:
        if not isinstance(child, Tag):
            continue
        if child.name == "div" and "additionalInfo" in (child.get("class") or []):
            break
        raw_text = clean_ws(child.get_text(" ", strip=True))
        if stop_prefixes and any(raw_text.startswith(p) for p in stop_prefixes):
            break

        if child.name == "h3":
            if current_feature is not None:
                current_feature["description"] = clean_ws("\n\n".join(p for p in current_feature.pop("_parts") if p))
                features.append(current_feature)
            current_feature = {
                "level": 0,
                "name": normalize_feature_title(child.get_text(" ", strip=True)),
                "_parts": [],
            }
            expect_level_meta = True
            continue

        if current_feature is None:
            if child.name == "p":
                if raw_text.startswith("Источник:"):
                    continue
                if raw_text:
                    intro_parts.append(format_block(child))
            continue

        if expect_level_meta and child.name == "p":
            m = re.search(r"(\d+)\s*[-–]?\s*[йяи]?\s*уров", raw_text.lower())
            if m:
                current_feature["level"] = int(m.group(1))
                expect_level_meta = False
                continue
            expect_level_meta = False

        block = format_block(child)
        if block:
            current_feature["_parts"].append(block)

    if current_feature is not None:
        current_feature["description"] = clean_ws("\n\n".join(p for p in current_feature.pop("_parts") if p))
        features.append(current_feature)

    if not intro_parts:
        raise RuntimeError(f"Empty intro description for {span_id}")
    if not features:
        raise RuntimeError(f"No features parsed for {span_id}")
    for f in features:
        if not f["level"] or not f["name"] or not f["description"]:
            raise RuntimeError(f"Incomplete feature parsed in {span_id}: {f}")

    out = {
        "id": subclass_id,
        "name": name,
        "nameEn": name_en,
        "source": source,
        "description": clean_ws("\n\n".join(intro_parts)),
        "features": features,
    }
    if aliases:
        out["aliases"] = aliases
    return out


def extract_ts_exports(sheet_root: Path) -> dict:
    compendium = sheet_root / "src" / "data" / "compendium"
    node_script = r"""
const fs = require("fs");
const path = require("path");
const dir = process.argv[1];

function extractDecl(file, name, openChar, closeChar) {
  const src = fs.readFileSync(path.join(dir, file), "utf8");
  const marker = "export const " + name;
  const start = src.indexOf(marker);
  if (start === -1) throw new Error(`Missing ${name} in ${file}`);
  const eqIdx = src.indexOf("= " + openChar, start);
  const bodyStart = eqIdx + 2;
  const endToken = "\n" + closeChar + ";";
  const endIdx = src.indexOf(endToken, bodyStart);
  if (endIdx === -1) throw new Error(`Missing end of ${name} in ${file}`);
  const expr = src.slice(bodyStart, endIdx + 2);
  return eval("(" + expr + ")");
}

const out = {
  classes: extractDecl("classes.ts", "DND_COMPENDIUM_CLASSES", "[", "]"),
  progression: extractDecl("class-progression.ts", "DND_CLASS_PROGRESSION", "{", "}"),
  expandedSpells: extractDecl("class-spells.ts", "SUBCLASS_EXPANDED_SPELLS", "{", "}"),
  fullClassSpells: extractDecl("class-spells.ts", "SUBCLASS_FULL_CLASS_SPELLS", "{", "}"),
  invocations: extractDecl("warlock-choices.ts", "WARLOCK_INVOCATIONS", "[", "]"),
  pactBoons: extractDecl("warlock-choices.ts", "WARLOCK_PACT_BOONS", "{", "}"),
  genieKinds: extractDecl("warlock-choices.ts", "GENIE_KINDS", "{", "}"),
  mysticArcanumSpells: extractDecl("warlock-choices.ts", "WARLOCK_MYSTIC_ARCANUM_SPELLS", "{", "}"),
};
process.stdout.write(JSON.stringify(out));
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(compendium)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(res.stdout)


def strip_combat(classes: list[dict]) -> list[dict]:
    core = copy.deepcopy(classes)
    for cls in core:
        cls.pop("combat", None)
        for sub in cls.get("subclasses", []):
            sub.pop("combat", None)
            for feat in sub.get("features", []):
                feat.pop("combat", None)
    return core


def build_banneret(fighter_json_path: Path, fighter_html: str) -> dict:
    fighter_data = json.loads(fighter_json_path.read_text(encoding="utf-8"))
    description = parse_dndsu_intro(fighter_html, "archetype.banneret")
    banneret_features = [
        {
            "level": f["level"],
            "name": f["name"],
            "description": clean_ws(f["description"]),
        }
        for f in fighter_data["features"]
        if f["subclassId"] == "banneret"
    ]
    if len(banneret_features) != 4:
        raise RuntimeError(f"Expected 4 banneret features in fighter.json, got {len(banneret_features)}")
    return {
        "id": "banneret",
        "name": "Рыцарь Пурпурного дракона",
        "nameEn": "Purple Dragon Knight (Banneret)",
        "source": "SCAG",
        "description": description,
        "features": banneret_features,
        "aliases": ["Знаменосец", "Banneret", "Purple Dragon Knight"],
    }


def verify_no_html(obj, ctx: str = "root") -> None:
    tag_re = re.compile(r"<[a-z/][^>]*>", re.I)
    if isinstance(obj, str):
        if tag_re.search(obj):
            raise RuntimeError(f"Leftover HTML tag in {ctx}: {obj[:120]}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            verify_no_html(item, f"{ctx}[{idx}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            verify_no_html(v, f"{ctx}.{k}")


def main() -> None:
    args = sys.argv[1:]
    refresh = "--refresh" in args
    positional = [a for a in args if not a.startswith("--")]
    sheet_root = Path(positional[0]) if positional else ROOT.parent / "dnd5e-character-sheet"
    if not sheet_root.is_dir():
        raise SystemExit(f"Не найдена папка dnd5e-character-sheet: {sheet_root}")

    ts_data = extract_ts_exports(sheet_root)

    # 1. Official 13 classes (excluding alt-barbarian)
    classes = [c for c in ts_data["classes"] if c["id"] != "alt-barbarian"]
    if [c["id"] for c in classes] != OFFICIAL_CLASS_IDS:
        got = [c["id"] for c in classes]
        missing = [cid for cid in OFFICIAL_CLASS_IDS if cid not in got]
        extra = [cid for cid in got if cid not in OFFICIAL_CLASS_IDS]
        if missing or extra:
            raise RuntimeError(f"Unexpected class list. missing={missing}, extra={extra}")

    # 2. Fetch dnd.su class pages for banneret intro, graviturgy, and lunar-sorcery
    fighter_html = fetch_dndsu_class("91-fighter", refresh=refresh)
    wizard_html = fetch_dndsu_class("105-wizard", refresh=refresh)
    sorcerer_html = fetch_dndsu_class("101-sorcerer", refresh=refresh)

    banneret = build_banneret(DATA_DIR / "fighter.json", fighter_html)
    graviturgy = parse_dndsu_subclass(
        wizard_html,
        "tradition.graviturgy",
        subclass_id="graviturgy",
        name="Магия гравитургии",
        name_en="Graviturgy Magic",
        source="EGW",
        aliases=["Гравитургия", "Школа гравитургии", "Graviturgy"],
        stop_prefixes=("Explorer's Guide to Wildemount не предоставляет правил",),
    )
    lunar_sorcery = parse_dndsu_subclass(
        sorcerer_html,
        "origin.lunar-sorcery",
        subclass_id="lunar-sorcery",
        name="Лунное чародейство",
        name_en="Lunar Sorcery",
        source="DSQ",
        aliases=["Лунная магия"],
    )

    def upsert_subclass(class_id: str, sub: dict) -> None:
        cls = next(c for c in classes if c["id"] == class_id)
        idx = next((i for i, s in enumerate(cls["subclasses"]) if s["id"] == sub["id"]), None)
        if idx is None:
            cls["subclasses"].append(sub)
        else:
            cls["subclasses"][idx] = sub

    upsert_subclass("fighter", banneret)
    upsert_subclass("wizard", graviturgy)
    upsert_subclass("sorcerer", lunar_sorcery)

    verify_no_html(classes, "classes")

    # 3. Core classes (no combat)
    classes_core = strip_combat(classes)

    # 4. Progression (only official 13 classes)
    progression = {
        k: v for k, v in ts_data["progression"].items() if k in OFFICIAL_CLASS_NAMES_RU
    }
    if set(progression.keys()) != OFFICIAL_CLASS_NAMES_RU:
        raise RuntimeError(f"Progression keys mismatch: {set(progression.keys()) ^ OFFICIAL_CLASS_NAMES_RU}")
    verify_no_html(progression, "progression")

    # 5. Class spells
    class_spells = {
        "expandedSpells": ts_data["expandedSpells"],
        "fullClassSpells": ts_data["fullClassSpells"],
    }
    verify_no_html(class_spells, "class_spells")

    # 6. Warlock choices
    warlock_choices = {
        "invocations": ts_data["invocations"],
        "pactBoons": ts_data["pactBoons"],
        "genieKinds": ts_data["genieKinds"],
        "mysticArcanumSpells": ts_data["mysticArcanumSpells"],
    }
    verify_no_html(warlock_choices, "warlock_choices")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "classes.json").write_text(json.dumps(classes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DATA_DIR / "classes-core.json").write_text(json.dumps(classes_core, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DATA_DIR / "class-progression.json").write_text(json.dumps(progression, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DATA_DIR / "class-spells.json").write_text(json.dumps(class_spells, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DATA_DIR / "warlock-choices.json").write_text(json.dumps(warlock_choices, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    total_subs = sum(len(c["subclasses"]) for c in classes)
    total_feats = sum(len(s["features"]) for c in classes for s in c["subclasses"])
    print(
        f"Built {len(classes)} classes, {total_subs} subclasses, {total_feats} subclass features, "
        f"{len(warlock_choices['invocations'])} invocations"
    )


if __name__ == "__main__":
    main()

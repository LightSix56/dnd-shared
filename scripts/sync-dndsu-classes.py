#!/usr/bin/env python3
"""Синхронизация классов, подклассов, прогрессии и классовых опций из кэша dnd.su (2014).

Читает HTML из .cache/dndsu_class/*.html (13 официальных классов, редакция 2014, только
официальные книги WotC до раздела Unearthed Arcana / Homebrew) и обновляет:
  - data/classes.json и data/classes-core.json
  - data/class-progression.json
  - data/class-options.json
  - data/warlock-choices.json (проставляет hidden: true для levelReq > 10)

Умения и опции выше 10 уровня не удаляются, а помечаются `"hidden": true` (скрываются
в экспорте src/classes.js и src/classes-core.js до включения уровней 11–20).
"""
from __future__ import annotations

import json
import pathlib
import re
import unicodedata
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "dndsu_class"
DATA_DIR = ROOT / "data"

MAX_ACTIVE_LEVEL = 10

CLASS_SPECS = [
    ("barbarian", "Варвар", "87-barbarian.html"),
    ("bard", "Бард", "88-bard.html"),
    ("cleric", "Жрец", "89-cleric.html"),
    ("druid", "Друид", "90-druid.html"),
    ("fighter", "Воин", "91-fighter.html"),
    ("monk", "Монах", "93-monk.html"),
    ("paladin", "Паладин", "94-paladin.html"),
    ("ranger", "Следопыт", "97-ranger.html"),
    ("rogue", "Плут", "99-rogue.html"),
    ("sorcerer", "Чародей", "101-sorcerer.html"),
    ("warlock", "Колдун", "104-warlock.html"),
    ("wizard", "Волшебник", "105-wizard.html"),
    ("artificer", "Изобретатель", "137-artificer.html"),
]

# Явное сопоставление старых названий подклассов в dnd-shared с каноничными названиями dnd.su
SUBCLASS_OLD_TO_DNDSU: dict[tuple[str, str], str] = {
    ("barbarian", "путь буйствующего"): "Путь бушующего в бою",
    ("barbarian", "путь хранителя предков"): "Путь предка-хранителя",
    ("barbarian", "путь вестника бури"): "Путь буревестника",
    ("barbarian", "путь ревностного яростника"): "Путь фанатика",
    ("fighter", "рунический рыцарь"): "Рунный рыцарь",
    ("paladin", "клятва часовых"): "Клятва смотрителей",
    ("ranger", "драконий страж"): "Наездник на дрейке",
    ("rogue", "головорез"): "Дуэлянт",
    ("rogue", "мастер интриг"): "Комбинатор",
    ("sorcerer", "драконья кровь"): "Наследие драконьей крови",
    ("warlock", "хексблейд (ведьмовской клинок)"): "Ведьмовской клинок",
    ("warlock", "джинн"): "Гений",
    ("wizard", "хронургия"): "Магия хронургии",
}

SUBCLASS_SECTION_MARKERS = (
    "архетип",
    "пути дикости",
    "коллегии бардов",
    "божественные домены",
    "круги друидов",
    "магические традиции",
    "священные клятвы",
    "происхождения чародея",
    "потусторонние покровители",
    "специализации изобретателя",
    "монастырские традиции",
)

STOP_MARKERS = ("unearthed arcana", "unofficial", "homebrew", "хоумбрю")


def norm(s: str) -> str:
    s = s.replace("\u200e", "").replace("\u200f", "").replace("\xa0", " ")
    s = s.lower().replace("ё", "е").replace("’", "'").replace("«", '"').replace("»", '"')
    return re.sub(r"\s+", " ", s).strip()


def clean_text(s: str) -> str:
    s = s.replace("\u200e", "").replace("\u200f", "").replace("\xa0", " ")
    # Убираем случайные HTML-скобки, если попались
    s = s.replace("<", "«").replace(">", "»")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    out = []
    prev_blank = False
    for ln in lines:
        if not ln:
            if not prev_blank and out:
                out.append("")
            prev_blank = True
        else:
            out.append(ln)
            prev_blank = False
    return "\n".join(out).strip()


def smart_title_ru(title: str) -> str:
    t = clean_text(title)
    if not t:
        return t
    # Если заголовок полностью в ВЕРХНЕМ РЕГИСТРЕ (как на dnd.su в h3), приводим к нормальному виду
    letters = [ch for ch in t if ch.isalpha()]
    if letters and all(ch.isupper() for ch in letters):
        t = t[0].upper() + t[1:].lower()
        # Возвращаем известные аббревиатуры
        t = re.sub(r"\bкд\b", "КД", t, flags=re.I)
        t = re.sub(r"\bхп\b", "ХП", t, flags=re.I)
        t = re.sub(r"\bтсе\b", "TCE", t, flags=re.I)
    return t


def table_to_text(tbl: Tag) -> str:
    rows_out = []
    for tr in tbl.find_all("tr"):
        cells = [clean_text(c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
        cells = [c for c in cells if c]
        if cells:
            rows_out.append(" | ".join(cells))
    return "\n".join(rows_out)


def node_to_text(node: Tag | NavigableString) -> str:
    if isinstance(node, NavigableString):
        return clean_text(str(node))
    if not isinstance(node, Tag):
        return ""
    if node.name in ("script", "style", "svg", "noscript"):
        return ""
    if node.name == "table":
        return table_to_text(node)
    if node.name in ("ul", "ol"):
        items = []
        for li in node.find_all("li", recursive=False):
            t = clean_text(li.get_text(" ", strip=True))
            if t:
                items.append(f"• {t}")
        return "\n".join(items)
    if node.name in ("p", "h4", "h5", "blockquote"):
        return clean_text(node.get_text(" ", strip=True))
    if node.name == "div":
        cls = " ".join(node.get("class") or [])
        # Пропускаем скрытые переключатели/рекламу, но сохраняем содержимое блоков
        if "TCE-feature-off" in cls:
            return ""
        parts = []
        for ch in node.children:
            t = node_to_text(ch)
            if t:
                parts.append(t)
        return "\n\n".join(parts)
    return clean_text(node.get_text(" ", strip=True))


def extract_level(text: str, default: int | None = None) -> int | None:
    head = text[:260]
    # Точный заголовок dnd.su: "3-й уровень, умение ..." или "1-й уровень, опциональное умение ..."
    m = re.match(r"^\s*(\d{1,2})[-–—]?(?:й|го|м|ом|ем)?\s*уров", head, re.I)
    if m:
        lv = int(m.group(1))
        if 1 <= lv <= 20:
            return lv
    m = re.search(
        r"(?:начиная с|на|достигнув|получаете на|с)\s*(\d{1,2})[-–—]?(?:го|м|й|ом|ем)?\s*уровн",
        head,
        re.I,
    )
    if m:
        lv = int(m.group(1))
        if 1 <= lv <= 20:
            return lv
    m = re.search(r"(\d{1,2})[-–—]?(?:й|го|м|ом|ем)?\s*уровн", head, re.I)
    if m:
        lv = int(m.group(1))
        if 1 <= lv <= 20:
            return lv
    return default


def strip_level_header_line(text: str) -> str:
    """Убирает служебную первую строку вроде '3-й уровень, умение плута', если следом идёт тело."""
    lines = text.splitlines()
    if len(lines) >= 2 and re.match(
        r"^\d{1,2}[-–—]?й\s+уровень,\s*(?:опциональное\s+)?умение\b", lines[0], re.I
    ):
        rest = "\n".join(lines[1:]).strip()
        if rest:
            return rest
    return text


def parse_base_features(desc: Tag) -> list[dict]:
    """Парсит все базовые умения класса (включая опциональные из .TCE-feature-on)."""
    h2_start = None
    for h2 in desc.find_all("h2"):
        if "Классовые умения" in h2.get_text(" ", strip=True):
            h2_start = h2
            break
    if not h2_start:
        return []

    features: list[dict] = []
    cur_feat: dict | None = None

    def flush_feat(f: dict | None):
        if not f:
            return
        body = clean_text("\n\n".join(p for p in f["parts"] if p))
        if not body:
            return
        lv = extract_level(body, default=f.get("level"))
        f["level"] = lv or 1
        f["description"] = strip_level_header_line(body)
        features.append(f)

    cur = h2_start.next_sibling
    while cur:
        if isinstance(cur, Tag) and cur.name == "h2":
            ht = norm(cur.get_text(" ", strip=True))
            if any(m in ht for m in SUBCLASS_SECTION_MARKERS) or any(m in ht for m in STOP_MARKERS):
                break
            # Пропускаем встроенные сворачиваемые врезки вроде "Изучение дикого облика", "Боевые приёмы", "Инфузии изобретателя"
            flush_feat(cur_feat)
            cur_feat = None
            nxt = cur.find_next_sibling()
            if nxt and isinstance(nxt, Tag) and nxt.name == "div" and "hide-next" in (cur.get("class") or []):
                cur = nxt.next_sibling
                continue
            cur = cur.next_sibling
            continue
        if isinstance(cur, Tag):
            cls = cur.get("class") or []
            if "TCE-feature-on" in cls:
                # Внутри блока .TCE-feature-on могут быть самостоятельные h3-умения или дополнения к текущему
                inner_h3s = cur.find_all("h3")
                if inner_h3s:
                    flush_feat(cur_feat)
                    cur_feat = None
                    for h3 in inner_h3s:
                        ft = {
                            "name": smart_title_ru(h3.get_text(" ", strip=True)),
                            "parts": [],
                            "optional": True,
                            "source": "TCE",
                        }
                        sib = h3.next_sibling
                        while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3")):
                            t = node_to_text(sib)
                            if t:
                                ft["parts"].append(t)
                            sib = sib.next_sibling
                        flush_feat(ft)
                else:
                    # Дополнение из TCE внутри текущего умения (например, новые стили боя / метамагия)
                    t = node_to_text(cur)
                    if t and cur_feat is not None:
                        cur_feat["parts"].append(t)
            elif "TCE-feature-off" in cls:
                pass
            elif cur.name == "h3":
                # Пропускаем врезки-спойлеры (например, "Хиты, владение и снаряжение", "Священные растения")
                if "spoiler_head" in cls:
                    flush_feat(cur_feat)
                    cur_feat = None
                    nxt = cur.find_next_sibling()
                    if nxt and isinstance(nxt, Tag) and nxt.name == "div":
                        cur = nxt.next_sibling
                        continue
                else:
                    flush_feat(cur_feat)
                    cur_feat = {
                        "name": smart_title_ru(cur.get_text(" ", strip=True)),
                        "parts": [],
                        "optional": False,
                    }
            elif cur_feat is not None:
                t = node_to_text(cur)
                if t:
                    cur_feat["parts"].append(t)
        cur = cur.next_sibling

    flush_feat(cur_feat)
    return features


def parse_official_subclasses(desc: Tag, default_subclass_level: int) -> list[dict]:
    """Парсит все официальные подклассы до секции Unearthed Arcana / Homebrew."""
    subclasses: list[dict] = []
    in_official = False

    for h2 in desc.find_all("h2"):
        title = clean_text(h2.get_text(" ", strip=True))
        tl = title.lower()
        classes = h2.get("class") or []

        if any(m in tl for m in STOP_MARKERS):
            break

        if any(m in tl for m in SUBCLASS_SECTION_MARKERS):
            in_official = True
            continue

        if not in_official:
            continue

        if "hide-next" not in classes:
            continue

        container = h2.find_next_sibling()
        if not container or not isinstance(container, Tag):
            continue

        # Собираем источник и вводное описание до первого h3
        intro_parts: list[str] = []
        source = ""
        for ch in container.children:
            if isinstance(ch, Tag) and ch.name == "h3":
                break
            t = node_to_text(ch)
            if not t:
                continue
            m_src = re.search(r"Источник:\s*«?([^»\n]+?)»?(?:\s*$|\s*\.)", t)
            if m_src and not source:
                source = m_src.group(1).strip()
                # Оставляем текст без префикса «Источник: ...»
                rest = re.sub(r"^Источник:\s*«?[^»\n]+?»?\s*", "", t).strip()
                if rest:
                    intro_parts.append(rest)
            else:
                intro_parts.append(t)

        # Собираем умения подкласса по h3
        sub_feats: list[dict] = []
        last_lv = default_subclass_level
        for h3 in container.find_all("h3"):
            # Пропускаем h3 внутри скрытых/неактивных блоков и врезок-примечаний
            if h3.find_parent(class_="TCE-feature-off") or h3.find_parent(class_="additionalInfo"):
                continue
            fname = smart_title_ru(h3.get_text(" ", strip=True))
            if any(skip in norm(fname) for skip in ("дюнамантия для не", "ограничение:")):
                continue
            parts: list[str] = []
            sib = h3.next_sibling
            while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3")):
                if isinstance(sib, Tag) and "TCE-feature-off" in (sib.get("class") or []):
                    sib = sib.next_sibling
                    continue
                t = node_to_text(sib)
                if t:
                    parts.append(t)
                sib = sib.next_sibling
            body = clean_text("\n\n".join(parts))
            if not body:
                continue
            lv = extract_level(body, default=last_lv) or last_lv
            last_lv = lv
            body_clean = strip_level_header_line(body)
            feat_obj: dict = {
                "level": lv,
                "name": fname,
                "description": body_clean,
            }
            if lv > MAX_ACTIVE_LEVEL:
                feat_obj["hidden"] = True
            sub_feats.append(feat_obj)

        subclasses.append(
            {
                "name": title,
                "source": source,
                "description": clean_text("\n\n".join(intro_parts)),
                "features": sub_feats,
            }
        )

    return subclasses


def extract_suboptions_from_feature_text(text: str) -> list[dict]:
    """Извлекает опции формата 'Название (опционально требование). Описание' или h4-блоки."""
    # Используется для извлечения списков из HTML-разметки
    return []


def extract_named_h4_or_strong_options(container: Tag, class_id: str, category: str) -> list[dict]:
    """Извлекает опции из блока dnd.su, где каждая опция начинается с h4 или <strong>Название</strong>."""
    options = []
    # Сначала пробуем h4
    h4s = container.find_all("h4")
    if h4s:
        for h4 in h4s:
            if h4.find_parent(class_="TCE-feature-off"):
                continue
            name = smart_title_ru(h4.get_text(" ", strip=True))
            parts = []
            sib = h4.next_sibling
            while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3", "h4")):
                t = node_to_text(sib)
                if t:
                    parts.append(t)
                sib = sib.next_sibling
            body = clean_text("\n\n".join(parts))
            if name and body:
                lv = extract_level(body, default=1) or 1
                # Для инфузий проверяем "Требование: N-й уровень"
                m_req = re.search(r"Требовани[ея]:[^\n]*?(\d{1,2})[-–—]?й\s*уров", body, re.I)
                if m_req:
                    lv = int(m_req.group(1))
                opt = {
                    "id": slugify(f"{category}-{name}"),
                    "name": name,
                    "classId": class_id,
                    "levelReq": lv,
                    "description": body,
                }
                if lv > MAX_ACTIVE_LEVEL:
                    opt["hidden"] = True
                options.append(opt)
    return options


CYR_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}


def slugify(text: str) -> str:
    s = "".join(CYR_MAP.get(ch, ch) for ch in text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def extract_fighting_styles(soups: dict[str, Tag]) -> list[dict]:
    """Собирает все официальные боевые стили (Воин, Паладин, Следопыт, PHB + TCE)."""
    styles_by_key: dict[str, dict] = {}
    for cid in ("fighter", "paladin", "ranger"):
        desc = soups[cid]
        for h3 in desc.find_all("h3"):
            if "боевой стиль" not in norm(h3.get_text(" ", strip=True)):
                continue
            # Проходим сиблингов до следующего h2/h3
            sib = h3.next_sibling
            while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3")):
                if isinstance(sib, Tag):
                    if "TCE-feature-off" in (sib.get("class") or []):
                        sib = sib.next_sibling
                        continue
                    # Ищем h4 или strong в начале p/div
                    blocks = sib.find_all("h4") if sib.name == "div" else ([sib] if sib.name == "h4" else [])
                    if blocks:
                        for h4 in blocks:
                            sname = smart_title_ru(h4.get_text(" ", strip=True))
                            # Пропускаем заголовки вроде "Универсальность..."
                            if any(w in norm(sname) for w in ("универсальность", "дополнительн")):
                                continue
                            p = h4.find_next_sibling("p")
                            if not p:
                                continue
                            body = clean_text(p.get_text(" ", strip=True))
                            k = norm(sname)
                            if k not in styles_by_key:
                                styles_by_key[k] = {
                                    "id": slugify(sname),
                                    "name": sname,
                                    "classes": [cid],
                                    "source": "TCE" if h4.find_parent(class_="TCE-feature-on") else "PHB",
                                    "description": body,
                                }
                            else:
                                if cid not in styles_by_key[k]["classes"]:
                                    styles_by_key[k]["classes"].append(cid)
                                if len(body) > len(styles_by_key[k]["description"]):
                                    styles_by_key[k]["description"] = body
                sib = sib.next_sibling
            break
    return list(styles_by_key.values())


def extract_metamagic(sorc_desc: Tag) -> list[dict]:
    """Собирает все официальные опции Метамагии Чародея (PHB + TCE)."""
    out = []
    seen = set()
    for h3 in sorc_desc.find_all("h3"):
        if norm(h3.get_text(" ", strip=True)) != "метамагия":
            continue
        sib = h3.next_sibling
        while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3")):
            if isinstance(sib, Tag) and "TCE-feature-off" not in (sib.get("class") or []):
                h4s = sib.find_all("h4") if sib.name == "div" else ([sib] if sib.name == "h4" else [])
                for h4 in h4s:
                    name = smart_title_ru(h4.get_text(" ", strip=True))
                    k = norm(name)
                    if k in seen:
                        continue
                    parts = []
                    ns = h4.next_sibling
                    while ns and not (isinstance(ns, Tag) and ns.name in ("h2", "h3", "h4")):
                        t = node_to_text(ns)
                        if t:
                            parts.append(t)
                        ns = ns.next_sibling
                    body = clean_text("\n\n".join(parts))
                    if body:
                        seen.add(k)
                        out.append(
                            {
                                "id": slugify(name),
                                "name": name,
                                "source": "TCE" if h4.find_parent(class_="TCE-feature-on") else "PHB",
                                "description": body,
                            }
                        )
            sib = sib.next_sibling
        break
    return out


def extract_artificer_infusions(art_desc: Tag) -> list[dict]:
    """Собирает все официальные инфузии Изобретателя с dnd.su."""
    for h2 in art_desc.find_all("h2"):
        if "инфузии изобретателя" in norm(h2.get_text(" ", strip=True)):
            container = h2.find_next_sibling()
            if not container or not isinstance(container, Tag):
                return []
            out = []
            for h3 in container.find_all(["h3", "h4"]):
                name = smart_title_ru(h3.get_text(" ", strip=True))
                parts = []
                sib = h3.next_sibling
                while sib and not (isinstance(sib, Tag) and sib.name in ("h2", "h3", "h4")):
                    t = node_to_text(sib)
                    if t:
                        parts.append(t)
                    sib = sib.next_sibling
                body = clean_text("\n\n".join(parts))
                if not body:
                    continue
                lv = 2
                m_req = re.search(r"Требовани[ея]:[^\n]*?(\d{1,2})[-–—]?й\s*уров", body, re.I)
                if m_req:
                    lv = int(m_req.group(1))
                obj: dict = {
                    "id": slugify(name),
                    "name": name,
                    "levelReq": lv,
                    "description": body,
                }
                if lv > MAX_ACTIVE_LEVEL:
                    obj["hidden"] = True
                out.append(obj)
            return out
    return []


def extract_monk_disciplines(monk_desc: Tag) -> list[dict]:
    """Собирает стихийные практики Монаха (Путь четырёх стихий)."""
    block = monk_desc.select_one('div[data-name="monk.elemental"]')
    if not block:
        return []
    out = []
    for p in block.find_all("p"):
        st = p.find("strong")
        if not st:
            continue
        raw_title = clean_text(st.get_text(" ", strip=True)).rstrip(".")
        full_text = clean_text(p.get_text(" ", strip=True))
        lv = 3
        m_req = re.search(r"требуется\s+(\d{1,2})[-–—]?\s*(?:й\s+)?уров", raw_title, re.I)
        if m_req:
            lv = int(m_req.group(1))
        clean_name = re.sub(r"\s*\([^)]*требуется[^)]*\)\s*", "", raw_title, flags=re.I).strip()
        body = full_text[len(clean_text(st.get_text(" ", strip=True))):].lstrip(" .—–-").strip()
        if clean_name and body:
            obj: dict = {
                "id": slugify(clean_name),
                "name": clean_name,
                "levelReq": lv,
                "description": body,
            }
            if lv > MAX_ACTIVE_LEVEL:
                obj["hidden"] = True
            out.append(obj)
    return out


def extract_fighter_options_from_fighter_json() -> dict:
    """Берёт структурированные приёмы, руны, выстрелы и пси-силы из data/fighter.json (уже с dnd.su)."""
    fjson = json.loads((DATA_DIR / "fighter.json").read_text(encoding="utf-8"))
    by_feat: dict[str, list[dict]] = {
        "maneuvers": [],
        "runes": [],
        "arcaneShots": [],
        "psionicPowers": [],
    }
    key_map = {
        ("battlemaster", "combat-superiority"): "maneuvers",
        ("rune-knight", "rune-carver"): "runes",
        ("arcane-archer", "arcane-shot"): "arcaneShots",
        ("psi-warrior", "psionic-power"): "psionicPowers",
        ("psi-warrior", "telekinetic-adept"): "psionicPowers",
    }
    for feat in fjson.get("features", []):
        bucket = key_map.get((feat.get("subclassId") or feat.get("subclass"), feat.get("id")))
        if not bucket:
            continue
        for opt in feat.get("options", []):
            lv = opt.get("level") or feat.get("level") or 3
            if bucket == "runes" and re.search(r"7[-–—]?й\s*уров", opt.get("description", ""), re.I):
                lv = 7
            entry: dict = {
                "id": opt["id"],
                "name": opt["name"],
                "levelReq": lv,
                "description": clean_text(opt.get("description", "")),
            }
            if lv > MAX_ACTIVE_LEVEL:
                entry["hidden"] = True
            by_feat[bucket].append(entry)
    return by_feat


def main() -> None:
    classes_data: list[dict] = json.loads((DATA_DIR / "classes.json").read_text(encoding="utf-8"))
    prog_data: dict[str, dict] = json.loads((DATA_DIR / "class-progression.json").read_text(encoding="utf-8"))
    warlock_data: dict = json.loads((DATA_DIR / "warlock-choices.json").read_text(encoding="utf-8"))

    classes_by_id = {c["id"]: c for c in classes_data}
    soups: dict[str, Tag] = {}

    total_subs_updated = 0
    total_sub_feats_active = 0
    total_sub_feats_hidden = 0
    total_base_feats_active = 0
    total_base_feats_hidden = 0

    for cid, cname, fname in CLASS_SPECS:
        html_path = CACHE_DIR / fname
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        desc = soup.select_one("div.desc.card__article-body, div.card__article-body, div.desc") or soup
        soups[cid] = desc

        cls_obj = classes_by_id[cid]
        prog_obj = prog_data[cname]

        # 1. Базовые умения (class-progression.json)
        base_feats = parse_base_features(desc)
        # Группируем по уровням 1..20
        by_level: dict[str, list[dict]] = {str(lv): [] for lv in range(1, 21)}
        subclass_lv = prog_obj.get("subclassLevel", cls_obj.get("subclassLevel", 3))
        subclass_levels = set(prog_obj.get("subclassFeatureLevels", []))

        for bf in base_feats:
            lv = bf["level"]
            entry: dict = {
                "name": bf["name"],
                "description": bf["description"],
            }
            if bf.get("optional"):
                entry["optional"] = True
                entry["source"] = bf.get("source", "TCE")
            # Отмечаем базовое умение выбора подкласса
            if lv == subclass_lv and any(
                w in norm(bf["name"])
                for w in (
                    "архетип", "путь", "коллег", "домен", "круг", "традиц",
                    "клятв", "происхожд", "покровител", "специальност", "специализац"
                )
            ):
                entry["isSubclassFeature"] = True
            if lv > MAX_ACTIVE_LEVEL:
                entry["hidden"] = True
                total_base_feats_hidden += 1
            else:
                total_base_feats_active += 1
            by_level[str(lv)].append(entry)

        # Убедимся, что на уровнях ASI и подкласса есть соответствующие маркеры (для мастера повышения уровня)
        for lv in prog_obj.get("asiLevels", []):
            lv_str = str(lv)
            if not any("увеличение характеристик" in norm(f["name"]) for f in by_level[lv_str]):
                asi_entry: dict = {
                    "name": "Увеличение характеристик",
                    "description": "Вы можете увеличить значение одной из ваших характеристик на 2 или двух характеристик на 1 (не выше 20), либо взять черту.",
                }
                if lv > MAX_ACTIVE_LEVEL:
                    asi_entry["hidden"] = True
                by_level[lv_str].append(asi_entry)

        for lv in sorted(subclass_levels):
            if lv == subclass_lv:
                continue
            lv_str = str(lv)
            if not any(f.get("isSubclassFeature") for f in by_level[lv_str]):
                sc_entry: dict = {
                    "name": f"Умение подкласса ({cls_obj.get('subclassTitle', 'Подкласс')})",
                    "description": f"Вы получаете умение выбранного подкласса ({cls_obj.get('subclassTitle', 'подкласс')}) {lv}-го уровня.",
                    "isSubclassFeature": True,
                }
                if lv > MAX_ACTIVE_LEVEL:
                    sc_entry["hidden"] = True
                by_level[lv_str].append(sc_entry)

        # Оставляем только непустые уровни (в отсортированном порядке 1..20)
        prog_obj["featuresByLevel"] = {k: v for k, v in by_level.items() if v}

        # 2. Подклассы (classes.json)
        dndsu_subs = parse_official_subclasses(desc, subclass_lv)
        dndsu_by_norm = {norm(s["name"]): s for s in dndsu_subs}

        for sc in cls_obj["subclasses"]:
            old_name = sc["name"]
            nk = norm(old_name)
            canonical_target = SUBCLASS_OLD_TO_DNDSU.get((cid, nk))
            dsub = dndsu_by_norm.get(norm(canonical_target)) if canonical_target else dndsu_by_norm.get(nk)
            if not dsub:
                # Проверяем по алиасам
                for al in sc.get("aliases") or []:
                    dsub = dndsu_by_norm.get(norm(al))
                    if dsub:
                        break
            if not dsub:
                raise RuntimeError(f"Не найден подкласс {cid}:{old_name} на странице dnd.su!")

            if norm(dsub["name"]) != nk:
                aliases = list(sc.get("aliases") or [])
                if old_name not in aliases:
                    aliases.append(old_name)
                sc["aliases"] = aliases
                sc["name"] = dsub["name"]

            if dsub["source"]:
                sc["source"] = dsub["source"]
            if dsub["description"]:
                sc["description"] = dsub["description"]

            # Обновляем умения подкласса, сохраняя возможные combat-поля со старых записей
            old_combat_by_norm = {
                norm(f["name"]): f["combat"] for f in sc.get("features", []) if "combat" in f
            }
            new_feats = []
            for df in dsub["features"]:
                nf = dict(df)
                old_c = old_combat_by_norm.get(norm(nf["name"]))
                if old_c is not None:
                    nf["combat"] = old_c
                if nf.get("hidden"):
                    total_sub_feats_hidden += 1
                else:
                    total_sub_feats_active += 1
                new_feats.append(nf)
            sc["features"] = new_feats
            total_subs_updated += 1

        print(
            f"  {cname}: base={len(base_feats)} (TCE={sum(1 for f in base_feats if f.get('optional'))}), "
            f"subs={len(cls_obj['subclasses'])}"
        )

    # 3. Классовые опции (class-options.json)
    fighter_opts = extract_fighter_options_from_fighter_json()
    class_options = {
        "fightingStyles": extract_fighting_styles(soups),
        "metamagic": extract_metamagic(soups["sorcerer"]),
        "artificerInfusions": extract_artificer_infusions(soups["artificer"]),
        "fighterManeuvers": fighter_opts["maneuvers"],
        "fighterRunes": fighter_opts["runes"],
        "fighterArcaneShots": fighter_opts["arcaneShots"],
        "fighterPsionicPowers": fighter_opts["psionicPowers"],
        "monkElementalDisciplines": extract_monk_disciplines(soups["monk"]),
    }

    # 4. Warlock choices: помечаем воззвания > 10 ур. как hidden: true
    w_hidden = 0
    for inv in warlock_data.get("invocations", []):
        if inv.get("levelReq", 0) > MAX_ACTIVE_LEVEL:
            inv["hidden"] = True
            w_hidden += 1
        else:
            inv.pop("hidden", None)

    # 5. Запись файлов
    (DATA_DIR / "classes.json").write_text(
        json.dumps(classes_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    # classes-core.json без combat
    core_classes = []
    for cls in classes_data:
        c2 = {k: v for k, v in cls.items() if k != "combat"}
        c2["subclasses"] = [
            {
                **{sk: sv for sk, sv in sc.items() if sk != "combat"},
                "features": [{fk: fv for fk, fv in f.items() if fk != "combat"} for f in sc["features"]],
            }
            for sc in cls["subclasses"]
        ]
        core_classes.append(c2)
    (DATA_DIR / "classes-core.json").write_text(
        json.dumps(core_classes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "class-progression.json").write_text(
        json.dumps(prog_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "class-options.json").write_text(
        json.dumps(class_options, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "warlock-choices.json").write_text(
        json.dumps(warlock_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("\n=== Итого ===")
    print(f"Подклассов обновлено: {total_subs_updated}")
    print(f"Базовые умения: активных (<=10)={total_base_feats_active}, скрытых (>10)={total_base_feats_hidden}")
    print(f"Умения подклассов: активных (<=10)={total_sub_feats_active}, скрытых (>10)={total_sub_feats_hidden}")
    print(f"Воззвания колдуна скрыто (>10): {w_hidden}")
    for k, v in class_options.items():
        act = sum(1 for x in v if not x.get("hidden"))
        hid = sum(1 for x in v if x.get("hidden"))
        print(f"  class-options.{k}: active={act}, hidden={hid}")


if __name__ == "__main__":
    main()

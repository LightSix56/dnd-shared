#!/usr/bin/env python3
"""Собирает data/races.json и data/races-core.json из кэша/страниц dnd.su/race/ (строго редакция 2014).

Запуск:
  python scripts/build-races.py [путь к dnd5e-character-sheet] [--refresh]
"""
from __future__ import annotations

import copy
import glob
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup, NavigableString, Tag

SHEET_META_PATH = os.path.join(os.path.dirname(__file__), "race-sheet-meta.json")

BASE_URL = "https://dnd.su"
CACHE_DIR = ".cache/dndsu_race"
PAGES_DIR = os.path.join(CACHE_DIR, "pages")

OFFICIAL_2014 = {
    "PH14", "POA", "VGM", "MTF", "GGR", "AI", "RLW", "MOT", "WBW", "SCC",
    "SDQ", "VRGR", "TCE", "OGA", "LR", "TP", "SAS", "FTD", "EGW", "SCAG", "MPMM",
}

ABILITY_MAP = {
    "силы": "СИЛ", "сила": "СИЛ",
    "ловкости": "ЛОВ", "ловкость": "ЛОВ",
    "телосложения": "ТЕЛ", "телосложение": "ТЕЛ",
    "интеллекта": "ИНТ", "интеллект": "ИНТ",
    "мудрости": "МДР", "мудрость": "МДР",
    "харизмы": "ХАР", "харизма": "ХАР",
}

NUM_WORDS = {
    "один": 1, "одного": 1, "одну": 1, "одной": 1, "одна": 1,
    "два": 2, "две": 2, "двух": 2, "три": 3, "трёх": 3, "трех": 3,
}

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}

SUBRACE_ID_MAP = {
    # Elf
    "высший эльф": ("high-elf", "High Elf"),
    "лесной эльф": ("wood-elf", "Wood Elf"),
    "тёмный эльф (дроу)": ("drow", "Drow"),
    "морской эльф (mtf)": ("sea-elf", "Sea Elf"),
    "шадар-кай (mtf)": ("shadar-kai", "Shadar-kai"),
    "эладрин (mtf)": ("eladrin", "Eladrin"),
    "метка тени (rlw)": ("mark-of-shadow", "Mark of Shadow Elf"),
    "бледный эльф (egw)": ("pallid-elf", "Pallid Elf"),
    # Dwarf
    "горный": ("mountain-dwarf", "Mountain Dwarf"),
    "холмовой": ("hill-dwarf", "Hill Dwarf"),
    "дуэргар (mtf)": ("duergar", "Duergar"),
    "метка опеки (rlw)": ("mark-of-warding", "Mark of Warding Dwarf"),
    # Gnome
    "лесной": ("forest-gnome", "Forest Gnome"),
    "скальный": ("rock-gnome", "Rock Gnome"),
    "глубинный (poa)": ("deep-gnome", "Deep Gnome (Svirfneblin)"),
    "метка письма (rlw)": ("mark-of-scribing", "Mark of Scribing Gnome"),
    # Halfling
    "коренастый": ("stout-halfling", "Stout Halfling"),
    "легконогий": ("lightfoot-halfling", "Lightfoot Halfling"),
    "призрачный полурослик (scag)": ("ghostwise-halfling", "Ghostwise Halfling"),
    "лотосденский полурослик (egw)": ("lotusden-halfling", "Lotusden Halfling"),
    "метка исцеления (rlw)": ("mark-of-healing", "Mark of Healing Halfling"),
    "метка гостеприимства (rlw)": ("mark-of-hospitality", "Mark of Hospitality Halfling"),
    # Dragonborn
    "драконокровный (egtw)": ("draconblood", "Draconblood Dragonborn"),
    "равенит (egtw)": ("ravenite", "Ravenite Dragonborn"),
    "металлические драконорождённые (ftd)": ("metallic-dragonborn", "Metallic Dragonborn"),
    "самоцветные драконорождённые (ftd)": ("gem-dragonborn", "Gem Dragonborn"),
    "цветные драконорождённые (ftd)": ("chromatic-dragonborn", "Chromatic Dragonborn"),
    # Human
    "стандартный человек": ("standard-human", "Standard Human"),
    "человек (вариантный)": ("variant-human", "Variant Human"),
    "метка поиска (rlw)": ("mark-of-finding", "Mark of Finding"),
    "метка ухода (rlw)": ("mark-of-handling", "Mark of Handling Human"),
    "метка создания (rlw)": ("mark-of-making", "Mark of Making Human"),
    "метка прохода (rlw)": ("mark-of-passage", "Mark of Passage Human"),
    "метка стража (rlw)": ("mark-of-sentinel", "Mark of Sentinel Human"),
    # Half-Elf
    "полуэльф фаэруна (scag)": ("half-elf-faerun", "Half-Elf Variant (SCAG)"),
    "метка обнаружения (rlw)": ("mark-of-detection", "Mark of Detection Half-Elf"),
    "метка бури (rlw)": ("mark-of-storm", "Mark of Storm Half-Elf"),
    # Tiefling
    "тифлинг фаэруна (scag)": ("tiefling-faerun", "Tiefling Variant (SCAG)"),
    "крылатый тифлинг (scag)": ("winged-tiefling", "Winged Tiefling"),
    "асмодей (mtf)": ("asmodeus", "Bloodline of Asmodeus"),
    "вельзевул (mtf)": ("baalzebul", "Bloodline of Baalzebul"),
    "гласия (mtf)": ("glasya", "Bloodline of Glasya"),
    "диспатер (mtf)": ("dispater", "Bloodline of Dispater"),
    "зариэль (mtf)": ("zariel", "Bloodline of Zariel"),
    "левистус (mtf)": ("levistus", "Bloodline of Levistus"),
    "маммон (mtf)": ("mammon", "Bloodline of Mammon"),
    "мефистофель (mtf)": ("mephistopheles", "Bloodline of Mephistopheles"),
    "фьёрна (mtf)": ("fierna", "Bloodline of Fierna"),
    # Aasimar
    "аасимар-защитник": ("protector-aasimar", "Protector Aasimar"),
    "аасимар-каратель": ("scourge-aasimar", "Scourge Aasimar"),
    "падший аасимар": ("fallen-aasimar", "Fallen Aasimar"),
    # Genasi
    "дженази воздуха": ("air-genasi", "Air Genasi"),
    "дженази земли": ("earth-genasi", "Earth Genasi"),
    "дженази огня": ("fire-genasi", "Fire Genasi"),
    "дженази воды": ("water-genasi", "Water Genasi"),
    # Gith
    "гитцераи": ("githzerai", "Githzerai"),
    "гитъянки": ("githyanki", "Githyanki"),
    # Shifter
    "зверошкуры": ("beasthide", "Beasthide Shifter"),
    "длиннозубы": ("longtooth", "Longtooth Shifter"),
    "быстроноги": ("swiftstride", "Swiftstride Shifter"),
    "дикие охотники": ("wildhunt", "Wildhunt Shifter"),
    # Orc / Goblin variants
    "орк (rlw)": ("orc-rlw", "Orc (Eberron)"),
    "орк (egw)": ("orc-egw", "Orc (Wildemount)"),
    "гоблины данквуда (am)": ("dankwood-goblin", "Dankwood Goblin"),
}

# Reprints on Legacy pages that duplicate the base race without mechanical changes
SETTING_REPRINTS_SKIP = {
    "багбир (erlw)",
    "хобгоблин (rlw)",
    "кентавр (mot)",
    "минотавр (mot)",
    "тритон (moot)",
    "гоблин (rlw)",
    "гоблин (ggr)",
}

LORE_H2_PREFIXES = (
    "таблицы ",
    "дварфы в ",
    "дуэргарские ",
    "дуэргары в ",
    "гиты в ",
    "рейдерские отряды",
    "группы гитцераев",
    "монстры как искатели",
    "полурослики – искатели",
    "полурослики - искатели",
)

NON_MECHANICAL_TRAITS = {
    "возраст", "мировоззрение", "рост и вес", "имена", "мужские имена", "женские имена",
    "фамилии", "прозвища", "внешний вид", "разновидности", "подрасы", "лидер", "лидеры",
    "штаб-квартира", "источник", "продолжительность жизни", "вес", "рост",
}

SKIP_TRAIT_NAMES_FOR_BASE = {"увеличение характеристик", "возраст", "мировоззрение"}

SHEET_ALIAS_OVERRIDES = {
    "dwarf": ["Дворф"],
    "genasi": ["Генази"],
    "genasi-mpmm": ["Генази (MPMM)"],
    "changeling": ["Подменыш (Чанглинг)", "Чанглинг"],
    "shifter": ["Перевертыш (Шифтер)"],
    "lizardfolk": ["Лизардфолк (Людоящер)", "Лизардфолк"],
    "simic-hybrid": ["Симикский гибрид"],
    "custom-lineage": ["Персонализированное происхождение", "Кастомное происхождение"],
    "grung": ["Гринг"],
    "yuan-ti-pureblood": ["yuan-ti", "Юань-ти чистокровный"],
    "githyanki-mpmm": ["Гитьянки (MPMM)"],
    "duergar-mpmm": ["Дуэргар (MPMM)"],
}

SUBRACE_ALIAS_OVERRIDES = {
    "protector-aasimar": ["aasimar-protector", "Защитник", "Protector"],
    "scourge-aasimar": ["aasimar-scourge", "Каратель", "Scourge"],
    "fallen-aasimar": ["aasimar-fallen", "Падший", "Fallen"],
    "high-elf": ["elf-high"],
    "wood-elf": ["elf-wood"],
    "drow": ["elf-drow", "Тёмный эльф (Дроу)", "Дроу"],
    "sea-elf": ["elf-sea", "Морской эльф"],
    "shadar-kai": ["elf-shadar-kai", "Шадар-кай"],
    "eladrin": ["elf-eladrin", "Эладрин"],
    "mountain-dwarf": ["dwarf-mountain", "Горный дворф"],
    "hill-dwarf": ["dwarf-hill", "Холмовой дворф"],
    "duergar": ["dwarf-duergar", "Серый дворф (Дуэргар)", "Дуэргар"],
    "forest-gnome": ["gnome-forest", "Лесной гном"],
    "rock-gnome": ["gnome-rock", "Скальный гном"],
    "deep-gnome": ["gnome-deep", "Глубинный гном (Свирфнеблин)", "Свирфнеблин"],
    "lightfoot-halfling": ["halfling-lightfoot"],
    "stout-halfling": ["halfling-stout"],
    "ghostwise-halfling": ["halfling-ghostwise", "Призрачный полурослик"],
    "lotusden-halfling": ["Лотосденский полурослик"],
    "metallic-dragonborn": ["dragonborn-metallic", "Металлический драконорожденный"],
    "gem-dragonborn": ["dragonborn-gem", "Драгоценный драконорожденный"],
    "chromatic-dragonborn": ["dragonborn-chromatic", "Хроматический драконорожденный"],
    "standard-human": ["human-standard"],
    "variant-human": ["human-variant", "Вариантный человек", "Альтернативный человек"],
    "winged-tiefling": ["tiefling-winged", "Крылатый тифлинг"],
    "asmodeus": ["tiefling-bloodline-asmodeus", "Тифлинг Асмодея"],
    "mephistopheles": ["tiefling-bloodline-mephistopheles", "Родословная Мефистофеля"],
    "levistus": ["tiefling-bloodline-levistus", "Родословная Левистуса"],
    "air-genasi": ["genasi-air", "Генази воздуха"],
    "earth-genasi": ["genasi-earth", "Генази земли"],
    "fire-genasi": ["genasi-fire", "Генази огня"],
    "water-genasi": ["genasi-water", "Генази воды"],
    "githyanki": ["gith-githyanki"],
    "githzerai": ["gith-githzerai"],
    "beasthide": ["shifter-beasthide", "Звериная шкура"],
    "longtooth": ["shifter-longtooth", "Длинный клык"],
    "swiftstride": ["shifter-swiftstride", "Быстрый шаг"],
    "wildhunt": ["shifter-wildhunt", "Дикая охота"],
}


def norm_space(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def slugify(text: str) -> str:
    s = text.lower().replace("ё", "е")
    out = []
    for ch in s:
        if ch in TRANSLIT:
            out.append(TRANSLIT[ch])
        elif ch.isascii() and ch.isalnum():
            out.append(ch)
        else:
            out.append("-")
    res = re.sub(r"-+", "-", "".join(out)).strip("-")
    return res or "trait"


def fetch_url(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")


def ensure_cache(refresh: bool = False) -> list[dict]:
    os.makedirs(PAGES_DIR, exist_ok=True)
    index_path = os.path.join(CACHE_DIR, "index.html")
    if refresh or not os.path.exists(index_path):
        html = fetch_url(BASE_URL + "/race/")
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(html)
    else:
        html = open(index_path, encoding="utf-8").read()

    soup = BeautifulSoup(html, "html.parser")
    entries = []
    for a in soup.select("a.tile-wrapper.race"):
        p_cls = a.parent.get("class", []) if a.parent else []
        src_classes = [
            c.replace("tile-", "")
            for c in p_cls
            if c.startswith("tile-") and c not in ("tile-source", "tile-filtered", "tile-wrapper")
        ]
        if not any(c in OFFICIAL_2014 for c in src_classes):
            continue
        if any(c in ("HB", "UA", "PH24") or c.startswith(("HB", "PS")) for c in src_classes):
            continue
        href = a["href"]
        slug = re.sub(r"^\d+-", "", href.strip("/").split("/")[-1])
        is_mpmm = "MPMM" in src_classes
        rid = f"{slug}-mpmm" if is_mpmm else slug
        src_book = "MPMM" if is_mpmm else next(c for c in src_classes if c in OFFICIAL_2014)
        cache_file = os.path.join(PAGES_DIR, href.strip("/").replace("/", "__") + ".html")
        entries.append({
            "id": rid,
            "href": href,
            "url": BASE_URL + href,
            "editionVariant": "mpmm" if is_mpmm else "legacy",
            "sourceBook": src_book,
            "cacheFile": cache_file,
        })

    def fetch_entry(e: dict) -> None:
        if not refresh and os.path.exists(e["cacheFile"]) and os.path.getsize(e["cacheFile"]) > 1000:
            return
        html_p = fetch_url(e["url"])
        with open(e["cacheFile"], "w", encoding="utf-8") as f:
            f.write(html_p)
        time.sleep(0.05)

    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(fetch_entry, entries))
    return entries


def load_sheet_meta(sheet_root: str | None = None) -> tuple[dict[str, dict], dict[str, dict]]:
    """Загружает снимок метаданных рас из scripts/race-sheet-meta.json (или из sheet_root при наличии)."""
    if sheet_root and os.path.isdir(sheet_root) and os.path.exists(os.path.join(os.path.dirname(__file__), "extract-race-sheet-meta.py")):
        from importlib.util import module_from_spec, spec_from_file_location
        spec = spec_from_file_location("extract_race_sheet_meta", os.path.join(os.path.dirname(__file__), "extract-race-sheet-meta.py"))
        if spec and spec.loader:
            mod = module_from_spec(spec)
            spec.loader.exec_module(mod)
            data = mod.extract_meta(sheet_root)
            return data.get("races", {}), data.get("subraces", {})

    if os.path.exists(SHEET_META_PATH):
        data = json.load(open(SHEET_META_PATH, encoding="utf-8"))
        return data.get("races", {}), data.get("subraces", {})

    return {}, {}


def resolve_category(entry: dict, meta_race: dict | None) -> str:
    if meta_race and meta_race.get("category"):
        return meta_race["category"]
    src_book = entry["sourceBook"]
    if entry["editionVariant"] == "mpmm" or src_book == "MPMM":
        return "multiverse"
    if src_book == "PH14":
        return "core"
    if src_book == "VRGR":
        return "lineage"
    if src_book == "SAS":
        return "spelljammer"
    return "setting"


def resolve_subrace_choices(meta_race: dict | None, meta_subraces: dict[str, dict], sid: str) -> dict | None:
    sub_meta = ((meta_race or {}).get("subraces") or {}).get(sid) or meta_subraces.get(sid)
    choices = (sub_meta or {}).get("choices")
    return copy.deepcopy(choices) if choices else None


def resolve_race_choices(entry: dict, size_val: str, meta_race: dict | None) -> dict | None:
    choices = copy.deepcopy((meta_race or {}).get("choices") or {})
    if size_val == "Средний или Маленький" and "sizeChoice" not in choices:
        choices["sizeChoice"] = ["Средний", "Маленький"]
    if entry["editionVariant"] == "mpmm" and "isFlexibleASI" not in choices:
        choices["isFlexibleASI"] = True
    return choices or None


def strip_ua_and_hb(desc: Tag) -> None:
    """Удаляет секции Unearthed Arcana и Homebrew со страницы расы."""
    for h in list(desc.find_all(["h2", "h3"])):
        if not h.parent:
            continue
        t = norm_space(h.get_text(" ", strip=True)).lower()
        if "unearthed arcana" in t or t == "homebrew" or re.search(r"\bua\b", t):
            for sib in list(h.find_next_siblings()):
                sib.decompose()
            h.decompose()


def split_title(raw_title: str) -> tuple[str, str]:
    m = re.match(r"^(.*?)\s*\[([^\]]+)\]\s*$", norm_space(raw_title))
    if m:
        return norm_space(m.group(1)), norm_space(m.group(2))
    return norm_space(raw_title), ""


def extract_source_code(title: str) -> tuple[str, str | None]:
    m = re.match(r"^(.*?)\s*\(([A-Za-z0-9:]+)\)\s*$", norm_space(title))
    if m:
        code = m.group(2).upper()
        if code == "EGTW":
            code = "EGW"
        elif code == "MOOT":
            code = "MOT"
        return norm_space(m.group(1)), code
    return norm_space(title), None


def is_non_mechanical(name: str) -> bool:
    n = name.lower().strip(".: ")
    if n in NON_MECHANICAL_TRAITS or n.startswith("источник"):
        return True
    if any(n.startswith(p) for p in ("мужские имена", "женские имена", "имена ", "фамилии", "прозвища", "случайные ")):
        return True
    return False


def parse_ability_bonuses(text: str) -> dict[str, int]:
    t = text.lower()
    if any(k in t for k in ("по вашему выбору увеличивается", "на ваш выбор", "одной характеристики", "трёх различных", "трех различных")):
        # Частично фиксированная + выбор: напр. Полуэльф ("Харизмы увеличивается на 2, а значения двух других...")
        if "всех ваших характеристик увеличивается на 1" in t:
            return {k: 1 for k in ("СИЛ", "ЛОВ", "ТЕЛ", "ИНТ", "МДР", "ХАР")}
        fixed: dict[str, int] = {}
        for clause in re.split(r"[,;]", t):
            if "выбор" in clause or "другой" in clause or "других" in clause:
                continue
            for ru, code in ABILITY_MAP.items():
                m = re.search(rf"\b{ru}\b[^.\d]{{0,35}}?на\s+(\d+)", clause)
                if m:
                    fixed[code] = int(m.group(1))
        return fixed
    if "всех ваших характеристик увеличивается на 1" in t:
        return {k: 1 for k in ("СИЛ", "ЛОВ", "ТЕЛ", "ИНТ", "МДР", "ХАР")}
    bonuses: dict[str, int] = {}
    for ru, code in ABILITY_MAP.items():
        # Значение вашей Ловкости увеличивается на 2 / Значения ваших Силы и Телосложения увеличиваются на 1
        m = re.search(rf"\b{ru}\b[^.;\d]{{0,40}}?(?:увеличива\w*\s+на|на)\s+(\d+)", t)
        if m:
            bonuses[code] = int(m.group(1))
    # Групповая формулировка: "Значения ваших Силы, Телосложения и Харизмы увеличиваются на 1"
    m_grp = re.search(r"значени[яе]\s+ваших\s+([^.]+?)\s+увеличива\w*\s+на\s+(\d+)", t)
    if m_grp:
        val = int(m_grp.group(2))
        for ru, code in ABILITY_MAP.items():
            if re.search(rf"\b{ru}\b", m_grp.group(1)):
                bonuses[code] = val
    # Штрафы (старый Кобольд/Орк VGM): "уменьшается на 2"
    for ru, code in ABILITY_MAP.items():
        m_neg = re.search(rf"\b{ru}\b[^.;\d]{{0,40}}?уменьша\w*\s+на\s+(\d+)", t)
        if m_neg:
            bonuses[code] = -int(m_neg.group(1))
    return bonuses


def parse_size(text: str) -> str:
    t = text.lower()
    m = re.search(r"ваш\s+размер\s*[—–\-:]?\s*([^.!]+)", t)
    target = m.group(1) if m else t
    has_small = "маленьк" in target
    has_med = "средн" in target
    if has_small and has_med:
        return "Средний или Маленький"
    if has_small:
        return "Маленький"
    return "Средний"


def parse_speeds(traits: list[dict], existing: dict | None = None, base_walk: int = 30) -> dict:
    speeds = {"walk": base_walk} if existing is None else dict(existing)
    walk_ref = speeds.get("walk", base_walk)
    for tr in traits:
        n = tr["name"].lower()
        t = tr["description"].lower()
        if "наследие предков" in n:
            continue
        # Не считаем временный полёт по кнопке с 3/5 уровня (Аасимар, Самоцветный драконорождённый) базовой скоростью полёта
        is_temp_active = any(k in t for k in ("начиная с 3-го уровня", "начиная с 5-го уровня", "на 1 минуту", "длится 1 минуту"))
        m_walk = re.search(r"скорост\w*\s+ходьбы[^.\d]{0,30}?(\d+)\s*фут", t)
        if m_walk and ("скорост" in n or "быстрые ноги" in n):
            speeds["walk"] = int(m_walk.group(1))
            walk_ref = speeds["walk"]
        if not is_temp_active:
            m_fly = re.search(r"(?:летать\s+со\s+скоростью\s+|скорост\w*\s+пол[её]та[^.\d]{0,20}?)(\d+)\s*фут", t)
            if m_fly:
                speeds["fly"] = int(m_fly.group(1))
            elif re.search(r"скорост\w*\s+пол[её]та[,\s]+равн\w*\s+(?:вашей\s+)?скорост[иь]\s+ходьбы", t):
                speeds["fly"] = walk_ref
            if "полёт" in n or "полет" in n or "крылат" in n:
                if "не носит" in t or "не должны носить" in t or "облачены" in t:
                    if "средн" in t:
                        speeds["flyNoHeavyOrMediumArmor"] = True
                    elif "тяж" in t:
                        speeds["flyNoHeavyArmor"] = True
        # плавание (включая "плаванья", "вашей скорость ходьбы", без фильтрации по названию черты)
        m_swim = re.search(r"(?:плыть\s+со\s+скоростью\s+|скорост\w*\s+плаван(?:ия|ья)[^.\d]{0,25}?)(\d+)\s*фут", t)
        if m_swim:
            speeds["swim"] = int(m_swim.group(1))
        elif re.search(r"скорост\w*\s+плаван(?:ия|ья)[,\s]+равн\w*\s+(?:вашей\s+)?скорост[иь]\s+ходьбы", t):
            speeds["swim"] = walk_ref
        # лазанье / карабканье
        m_climb = re.search(r"(?:лазать\s+со\s+скоростью\s+|скорост\w*\s+(?:лазан(?:ия|ья)|карабкан(?:ия|ья))[^.\d]{0,25}?)(\d+)\s*фут", t)
        if m_climb:
            speeds["climb"] = int(m_climb.group(1))
        elif re.search(r"скорост\w*\s+(?:лазан(?:ия|ья)|карабкан(?:ия|ья))[,\s]+равн\w*\s+(?:вашей\s+)?скорост[иь]\s+ходьбы", t):
            speeds["climb"] = walk_ref
        # копание
        m_burrow = re.search(r"скорост\w*\s+копан(?:ия|ья)[^.\d]{0,20}?(\d+)\s*фут", t)
        if m_burrow:
            speeds["burrow"] = int(m_burrow.group(1))
    return speeds


def parse_darkvision(traits: list[dict], default: int = 0) -> int:
    dv = default
    for tr in traits:
        n = tr["name"].lower()
        t = tr["description"].lower()
        if "тёмное зрение" in n or "темное зрение" in n or "тёмного зрения" in t or "темного зрения" in t:
            m = re.search(r"(\d+)\s*фут", t)
            if m:
                val = int(m.group(1))
                if val in (60, 120):
                    dv = max(dv, val)
    return dv


def parse_languages(text: str) -> list[str]:
    langs: list[str] = []
    if "Общем" in text or "Общий" in text:
        langs.append("Общий")
    # Выделяем языки с заглавной буквы в предложении "говорить, читать и писать на ..."
    m = re.search(r"(?:говор|разговарива|чита|пиш)[^.]+", text, re.I)
    if m:
        seg = m.group(0)
        known = {
            "Эльфийском": "Эльфийский", "Эльфийский": "Эльфийский",
            "Дварфийском": "Дворфийский", "Дворфийском": "Дворфийский", "Дварфском": "Дворфийский",
            "Гномьем": "Гномий", "Гномском": "Гномий",
            "Полуросликов": "Язык полуросликов",
            "Драконьем": "Драконий",
            "Орочьем": "Орочий",
            "Инфернальном": "Инфернальный",
            "Небесном": "Небесный",
            "Гоблинском": "Гоблинский",
            "Великаньем": "Великаний",
            "Сильване": "Сильван",
            "Первичном": "Первичный", "Первичный": "Первичный",
            "Ауране": "Ауран", "Акване": "Акван", "Игнане": "Игнан", "Терране": "Терран",
            "Глубинной Речи": "Глубинная речь", "Подземном": "Подземный",
            "Гитском": "Гитский",
            "Ведалкенском": "Ведалкенский",
            "Леонинском": "Леонинский",
            "Локсодонском": "Локсодонский",
            "Минотаврском": "Минотаврский",
            "Ааракокр": "Язык ааракокр",
            "Грунгов": "Язык грунгов",
            "Кендер": "Язык кендеров",
            "Три-крин": "Три-крин",
        }
        for k, v in known.items():
            if k.lower() in seg.lower() and v not in langs:
                langs.append(v)
        if re.search(r"ещ[её]\s+(?:на\s+)?одн|дополнительно\w*\s+язык|на\s+ваш\s+выбор|по\s+вашему\s+выбору", seg, re.I):
            if not any("выбор" in x.lower() for x in langs):
                langs.append("Дополнительный язык на выбор")
    return langs or ["Общий"]


def extract_combat_info(name: str, desc: str) -> tuple[bool, dict | None]:
    nl = name.lower()
    tl = desc.lower()
    combat: dict = {}

    if any(k in nl for k in ("тёмное зрение", "темное зрение")):
        m = re.search(r"(\d+)\s*фут", tl)
        return True, {"darkvision": int(m.group(1))} if m else {"darkvision": 60}

    if any(k in nl for k in ("полёт", "полет", "скорость", "быстрые ноги", "пловец", "лаза", "прыжок", "шаг фей", "фейский шаг")):
        if any(k in tl for k in ("скорост", "полёт", "полет", "плаван", "карабкан", "телепорт", "прыг")):
            combat["kind"] = "movement"

    # Сопротивление урону
    dmg_types = {
        "огнём": "fire", "огнем": "fire", "огню": "fire",
        "холодом": "cold", "холоду": "cold",
        "ядом": "poison", "яду": "poison",
        "кислотой": "acid", "кислоте": "acid",
        "электричеством": "lightning", "электричеству": "lightning",
        "некротической": "necrotic", "некротическим": "necrotic",
        "излучением": "radiant", "излучению": "radiant",
        "психической": "psychic", "психическим": "psychic",
        "звуком": "thunder", "звуку": "thunder",
        "силовым": "force",
    }
    if "сопротивление" in tl:
        res = [v for k, v in dmg_types.items() if k in tl]
        if res:
            combat["resistances"] = sorted(set(res))

    # Преимущества на спасброски
    if "преимуществом" in tl and "спасброс" in tl:
        combat["saveAdvantage"] = True

    # Естественное оружие (к4 / к6 / d4 / d6)
    m_nw = re.search(r"(?:безоружн\w*\s+(?:атак\w*|удар\w*)|природн\w*\s+оружи\w*|когт\w*|укус\w*|рог\w*|копыт\w*|клыки|клюв).{0,220}?(1[кd](?:4|6|8|10))", tl, re.S)
    if m_nw:
        combat["naturalWeapon"] = m_nw.group(1).replace("к", "d")

    # Оружие дыхания
    if "оружие дыхания" in nl or "дыхание" in nl:
        combat["breathWeapon"] = True

    # Бонус к КД / природный доспех
    if "кд" in tl or "класс доспеха" in tl:
        combat["acModifier"] = True

    # Хиты за уровень
    if "максимум ваших хитов" in tl and "уровень" in tl:
        combat["hpPerLevel"] = 1

    # Врождённые заклинания
    if "заклинан" in tl or "заговор" in tl:
        combat["innateSpellcasting"] = True

    # Действие / бонусное действие / реакция
    if "бонусным действием" in tl or "в качестве бонусного действия" in tl:
        combat["actionType"] = "bonus"
    elif "реакцией" in tl or "в качестве реакции" in tl:
        combat["actionType"] = "reaction"
    elif "действием" in tl:
        combat["actionType"] = "action"

    # Прочие важные боевые маркеры
    combat_keywords = (
        "спасброс", "атак", "урон", "хит", "вдохновени", "кд", "сопротивлен",
        "преимуществ", "помех", "состояни", "инициатив", "передышк", "непреклонн",
        "ярость мелкого", "скрытност", "устойчивост", "критическ", "телепорт",
        "испуг", "очарован", "усып", "отравлен", "болезн", "чувствительность к солнцу",
        "владеете", "доспех", "оруж", "щит",
    )
    is_combat = bool(combat) or any(k in tl for k in combat_keywords)
    if nl in ("размер", "языки", "увеличение характеристик", "вид существа", "владение инструментами"):
        is_combat = nl == "вид существа"
        combat = {"creatureType": True} if nl == "вид существа" else {}
    return is_combat, (combat if combat else None)


def parse_traits_from_elements(elements: list[Tag], used_ids: set[str], extra_skip: set[str] | None = None) -> list[dict]:
    traits: list[dict] = []
    skip_names = set(NON_MECHANICAL_TRAITS)
    if extra_skip:
        skip_names |= extra_skip

    i = 0
    while i < len(elements):
        el = elements[i]
        if not isinstance(el, Tag):
            i += 1
            continue
        if el.name == "p":
            # Найти заголовок черты: <strong>, <b>, <span class="article-body__feature-name">, <span class="dnd-feature-name">
            name_tag = (
                el.find("span", class_=re.compile(r"(article-body__feature-name|dnd-feature-name)"))
                or el.find(["strong", "b"])
            )
            if name_tag:
                # Убедимся, что тег названия идёт в начале абзаца
                full_text = norm_space(el.get_text(" ", strip=True))
                raw_name = norm_space(name_tag.get_text(" ", strip=True)).strip(".: ")
                if raw_name and full_text.startswith(raw_name) and not is_non_mechanical(raw_name) and raw_name.lower() not in skip_names:
                    rest = full_text[len(raw_name):].lstrip(".: ").strip()
                    parts = [rest] if rest else []
                    # Собираем продолжения: последующие <p> без заголовка черты и <ul>
                    j = i + 1
                    while j < len(elements):
                        nxt = elements[j]
                        if not isinstance(nxt, Tag):
                            j += 1
                            continue
                        if nxt.name == "ul" and "new-article-menu" not in (nxt.get("class") or []):
                            lis = [norm_space(li.get_text(" ", strip=True)) for li in nxt.find_all("li", recursive=False)]
                            if lis:
                                parts.append(" ".join(f"• {x}" for x in lis))
                            j += 1
                            continue
                        if nxt.name == "p":
                            nxt_tag = (
                                nxt.find("span", class_=re.compile(r"(article-body__feature-name|dnd-feature-name)"))
                                or nxt.find(["strong", "b"])
                            )
                            nxt_txt = norm_space(nxt.get_text(" ", strip=True))
                            if nxt_tag and nxt_txt.startswith(norm_space(nxt_tag.get_text(" ", strip=True))):
                                break
                            if nxt_txt:
                                parts.append(nxt_txt)
                            j += 1
                            continue
                        if nxt.name == "table":
                            if raw_name.lower() in ("скорость", "размер", "языки", "увеличение характеристик"):
                                j += 1
                                continue
                            # Компактная таблица внутри черты (например, Оружие дыхания драконорождённого)
                            rows = []
                            for tr in nxt.find_all("tr"):
                                cols = [norm_space(td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]
                                if any(cols):
                                    rows.append(" | ".join(cols))
                            if rows:
                                parts.append("\n".join(rows))
                            j += 1
                            continue
                        break
                    desc = "\n".join(p for p in parts if p).strip()
                    if desc:
                        base_id = slugify(raw_name)
                        tid = base_id
                        k = 2
                        while tid in used_ids:
                            tid = f"{base_id}-{k}"
                            k += 1
                        used_ids.add(tid)
                        combat_rel, combat_obj = extract_combat_info(raw_name, desc)
                        t_obj: dict = {
                            "id": tid,
                            "name": raw_name,
                            "description": desc,
                            "combatRelevant": combat_rel,
                        }
                        m_lvl = re.search(r"начиная с (\d+)-го уровня|на (\d+)-м уровне", desc.lower())
                        if m_lvl:
                            lvl = int(m_lvl.group(1) or m_lvl.group(2))
                            if lvl > 1:
                                t_obj["minLevel"] = lvl
                        if combat_obj:
                            t_obj["combat"] = combat_obj
                        traits.append(t_obj)
                    i = j
                    continue
        i += 1
    return traits


def load_spell_lookup() -> dict[str, dict]:
    lookup: dict[str, dict] = {}
    spells_path = os.path.join("data", "spells.json")
    if not os.path.exists(spells_path):
        return lookup
    for sp in json.load(open(spells_path, encoding="utf-8")):
        en = norm_space(sp.get("nameEn", "")).lower().replace("’", "'")
        ru = norm_space(sp.get("name", "")).lower().replace("ё", "е")
        entry = {"name": sp["name"], "level": sp["level"]}
        if en:
            lookup[en] = entry
        if ru:
            lookup[ru] = entry
        for al in sp.get("aliasesEn") or []:
            lookup[norm_space(al).lower().replace("’", "'")] = entry
    return lookup


def extract_progression(traits: list[dict], subrace_id: str | None = None, spell_lookup: dict[str, dict] | None = None) -> list[dict]:
    items: list[dict] = []
    seen = set()
    spell_lookup = spell_lookup or {}
    for tr in traits:
        desc = tr["description"]
        for sent in re.split(r"(?<=[.!])\s+|\n+", desc):
            sent_clean = sent.strip()
            if not sent_clean:
                continue
            low = sent_clean.lower()
            # Исключаем "как заклинание 2-го уровня" (это круг заклинания, не уровень персонажа)
            cleaned_for_lvl = re.sub(r"как\s+заклинан\w*\s+\d+-го\s+уровн\w*", "", low)
            # 1) Масштабирование урона по нескольким уровням в одном предложении
            # (например: "6-м уровне ... 11-м ... 16-м уровне" или "5-м, 11-м и 17-м уровнях" или "на 11 (3к10) и 17 (4к10) уровнях")
            multi_lvls = [int(x) for x in re.findall(r"(?:^|\s|до\s+\d+к\d+\s+на\s+)(\d+)(?:-м|-го)?(?:\s*\([^)]+\))?(?=\s*(?:,|и\s+\d+|уровн))", cleaned_for_lvl)]
            if len(multi_lvls) >= 2 and "уровн" in cleaned_for_lvl:
                for lvl in multi_lvls:
                    if 2 <= lvl <= 20:
                        key = (lvl, tr["id"], subrace_id, "")
                        if key not in seen:
                            seen.add(key)
                            it = {
                                "level": lvl,
                                "traitId": tr["id"],
                                "name": f"{tr['name']} ({lvl} ур.)",
                                "description": sent_clean,
                            }
                            if subrace_id:
                                it["subraceId"] = subrace_id
                            items.append(it)
                continue

            # 2) Отдельное упоминание уровня персонажа ("Начиная с 3-го уровня...", "При достижении 3-го уровня...", "На 5-м уровне...")
            lvls_found = [
                int(m.group(1))
                for m in re.finditer(r"\b(?:начиная с|при достижении|достиг\w*|на)\s+(\d+)-(?:го|м)\s+уровн", cleaned_for_lvl)
            ]
            for lvl in lvls_found:
                if lvl < 2 or lvl > 20:
                    continue
                spell_obj = None
                m_sp = re.search(
                    r"(?:накладывать|наложить|творить|использовать)\s+(?:один\s+раз\s+)?(?:на\s+себя\s+)?(?:заклинание\s+|заговор\s+)?([а-яёА-ЯЁ\-\s]+?)\s*\[([^\]]+)\]",
                    sent_clean,
                    re.I,
                )
                if m_sp:
                    sp_ru_raw = norm_space(m_sp.group(1))
                    sp_ru_raw = re.sub(r"^(?:один раз|также|еще раз|заклинание|заговор)\s+", "", sp_ru_raw, flags=re.I)
                    sp_en_key = norm_space(m_sp.group(2)).lower().replace("’", "'")
                    auth = spell_lookup.get(sp_en_key) or spell_lookup.get(sp_ru_raw.lower().replace("ё", "е"))
                    m_circle = re.search(r"как заклинание (\d+)-го уровня", low)
                    if auth:
                        sp_lvl = int(m_circle.group(1)) if m_circle else auth["level"]
                        spell_obj = {"name": auth["name"], "level": sp_lvl}
                    else:
                        sp_lvl = 0 if "заговор" in low else (1 if lvl <= 3 else 2)
                        if m_circle:
                            sp_lvl = int(m_circle.group(1))
                        spell_obj = {"name": sp_ru_raw, "level": sp_lvl}
                key = (lvl, tr["id"], subrace_id, spell_obj["name"] if spell_obj else "")
                if key in seen:
                    continue
                seen.add(key)
                it = {
                    "level": lvl,
                    "traitId": tr["id"],
                    "name": f"{tr['name']}" + (f" ({spell_obj['name']})" if spell_obj else f" ({lvl} ур.)"),
                    "description": sent_clean,
                }
                if subrace_id:
                    it["subraceId"] = subrace_id
                if spell_obj:
                    it["spell"] = spell_obj
                items.append(it)
    return items


def parse_race_page(entry: dict, meta_races: dict[str, dict], meta_subraces: dict[str, dict], spell_lookup: dict[str, dict]) -> dict:
    meta_race = meta_races.get(entry["id"])
    sheet_sub_aliases = {
        sid: set(smeta.get("aliases") or [])
        for sid, smeta in {**meta_subraces, **((meta_race or {}).get("subraces") or {})}.items()
    }
    soup = BeautifulSoup(open(entry["cacheFile"], encoding="utf-8").read(), "html.parser")
    raw_title = soup.select_one(".card-title").get_text(" ", strip=True)
    name_ru, name_en = split_title(raw_title)

    params = soup.select_one("ul.params.card__article-body")
    source_full = ""
    if params:
        for li in params.select("li"):
            t = norm_space(li.get_text(" ", strip=True))
            if t.startswith("Источник:"):
                source_full = re.sub(r"^Источник:\s*[«\"]?\s*|\s*[»\"]?\s*$", "", t).strip()

    desc_div = soup.select_one("div.desc.card__article-body")
    strip_ua_and_hb(desc_div)

    # Краткое описание (первые лорные абзацы до заголовков или до начала "Особенности ...")
    intro_parts = []
    for ch in desc_div.children:
        if not isinstance(ch, Tag):
            continue
        if ch.name == "h2":
            break
        if ch.name == "h3":
            if re.search(r"^особенности\b", norm_space(ch.get_text(" ", strip=True)), re.I):
                break
            continue
        if ch.name == "p":
            txt = norm_space(ch.get_text(" ", strip=True))
            if not txt or "Смотрите статью" in txt:
                continue
            if len(txt) > 30 and not ch.find("strong"):
                intro_parts.append(txt)
                if len(intro_parts) >= 2:
                    break
    description = " ".join(intro_parts)

    # Определяем механические черты базы и подрасы
    base_traits: list[dict] = []
    subraces: list[dict] = []
    used_base_ids: set[str] = set()

    # Особый случай: dwarf / gnome с div.multiforo-holder
    holder = desc_div.select_one(".multiforo-holder")
    if holder:
        tabs = []
        for mf in holder.select(":scope > div.multiforo"):
            cap_html = mf.get("caption", "")
            cap_text = norm_space(BeautifulSoup(cap_html, "html.parser").get_text(" ", strip=True))
            if "mpmm" in cap_text.lower():
                continue
            inner = mf.find("div") or mf
            els = [c for c in inner.children if isinstance(c, Tag)]
            used_tab_ids: set[str] = set()
            t_list = parse_traits_from_elements(els, used_tab_ids)
            tabs.append((cap_text, t_list))

        # Общие черты (встречаются с тем же названием и описанием во всех основных вкладках)
        if tabs:
            base_names = []
            # Базовые стандартные черты, общие для расы
            first_map = {t["name"]: t for t in tabs[0][1]}
            common_names = set()
            for t in tabs[0][1]:
                if t["name"] == "Увеличение характеристик":
                    continue
                if all(any(x["name"] == t["name"] and x["description"] == t["description"] for x in tl) for _, tl in tabs[:2]):
                    common_names.add(t["name"])
            for t in tabs[0][1]:
                if t["name"] in common_names:
                    base_traits.append(t)
                    used_base_ids.add(t["id"])
                    base_names.append(t["name"])

            # Для Дварфа и Гнома базовое Увеличение характеристик (+2 ТЕЛ / +2 ИНТ)
            base_asi = {"ТЕЛ": 2} if entry["id"] == "dwarf" else {"ИНТ": 2}

            for cap_text, t_list in tabs:
                clean_cap, sub_src = extract_source_code(cap_text)
                sid, s_en = SUBRACE_ID_MAP.get(cap_text.lower(), (slugify(clean_cap), clean_cap))
                # Подраса: всё, чего нет в base_names
                sub_traits = [t for t in t_list if t["name"] not in common_names]
                # Оставляем дельту характеристик подрасы
                asi_tr = next((t for t in sub_traits if t["name"] == "Увеличение характеристик"), None)
                sub_asi = {}
                if asi_tr:
                    parsed_asi = parse_ability_bonuses(asi_tr["description"])
                    sub_asi = {k: v for k, v in parsed_asi.items() if k not in base_asi}
                sub_dv = parse_darkvision(sub_traits, 0)
                sub_speeds = parse_speeds(sub_traits, {}, base_walk=25)
                sub_aliases = sorted(set(SUBRACE_ALIAS_OVERRIDES.get(sid, [])) | set(sheet_sub_aliases.get(sid, set())) | {cap_text, clean_cap, s_en})
                sr_name = (
                    f"{clean_cap} {'дварф' if entry['id'] == 'dwarf' else 'гном'}"
                    if cap_text.lower() in ("горный", "холмовой", "лесной", "скальный")
                    else ("Глубинный гном" if sid == "deep-gnome" else clean_cap)
                )
                sr_obj: dict = {
                    "id": sid,
                    "name": sr_name,
                    "nameEn": s_en,
                    "description": sub_traits[0]["description"] if sub_traits else "",
                    "abilityBonuses": sub_asi,
                    "traits": sub_traits,
                    "aliases": sub_aliases,
                }
                if sub_src:
                    sr_obj["sourceBook"] = sub_src
                if sub_speeds:
                    sr_obj["speeds"] = sub_speeds
                if sub_dv > 60:
                    sr_obj["darkvision"] = sub_dv
                subraces.append(sr_obj)
    else:
        # Обычные страницы: ищем блок "Особенности ..." (или custom-lineage целиком)
        children = [c for c in desc_div.children if isinstance(c, Tag)]
        start_idx = 0
        if entry["id"] != "custom-lineage":
            for idx, ch in enumerate(children):
                if ch.name in ("h2", "h3"):
                    ht = norm_space(ch.get_text(" ", strip=True))
                    if re.search(r"^особенности\b", ht, re.I):
                        start_idx = idx + 1
                        break
        # Идём от start_idx до первого h2
        base_els = []
        for ch in children[start_idx:]:
            if ch.name == "h2":
                break
            if ch.name == "div" and "additionalInfo" in (ch.get("class") or []):
                # Человек (Вариантный): Альтернативные особенности людей
                h3_alt = ch.find("h3")
                if h3_alt and "альтернативные особенности" in h3_alt.get_text(" ", strip=True).lower():
                    alt_els = [x for x in ch.children if isinstance(x, Tag)]
                    alt_traits = parse_traits_from_elements(alt_els, set())
                    if alt_traits:
                        subraces.append({
                            "id": "variant-human",
                            "name": "Человек (Вариантный)",
                            "nameEn": "Variant Human",
                            "sourceBook": "PH14",
                            "description": norm_space(ch.find("p").get_text(" ", strip=True)) if ch.find("p") else "",
                            "abilityBonuses": {},
                            "traits": alt_traits,
                            "aliases": sorted(set(SUBRACE_ALIAS_OVERRIDES.get("variant-human", [])) | {"Человек (Вариантный)", "Variant Human", "human-variant"}),
                        })
                continue
            base_els.append(ch)
        base_traits = parse_traits_from_elements(base_els, used_base_ids)

        # Если Человек (Стандартный), добавим standard-human подрасу для совместимости со sheet
        if entry["id"] == "human":
            subraces.insert(0, {
                "id": "standard-human",
                "name": "Стандартный человек",
                "nameEn": "Standard Human",
                "sourceBook": "PH14",
                "description": "Значение всех ваших характеристик увеличивается на 1.",
                "abilityBonuses": {k: 1 for k in ("СИЛ", "ЛОВ", "ТЕЛ", "ИНТ", "МДР", "ХАР")},
                "traits": [t for t in base_traits if t["name"] == "Увеличение характеристик"] or base_traits[:1],
                "aliases": ["human-standard", "Standard Human", "Стандартный человек"],
            })

        # Подрасы в <h2 class="bigSectionTitle hide-next"> + <div class="hide-wrapper">
        for h2 in desc_div.select("h2.hide-next"):
            raw_h2 = norm_space(h2.get_text(" ", strip=True))
            low_h2 = raw_h2.lower()
            if any(low_h2.startswith(p) for p in LORE_H2_PREFIXES) or low_h2 in SETTING_REPRINTS_SKIP:
                continue
            hw = h2.find_next_sibling("div", class_="hide-wrapper")
            if not hw:
                continue
            inner_els = [c for c in hw.children if isinstance(c, Tag)]
            # В некоторых FTD / SCAG обёртках есть вложенный <div bis_skin_checked...> или <h3 class="underlined">Особенности...</h3>
            flat_els: list[Tag] = []
            for el in inner_els:
                if el.name == "div" and not any(c in (el.get("class") or []) for c in ("additionalInfo",)):
                    flat_els.extend(c for c in el.children if isinstance(c, Tag))
                else:
                    flat_els.append(el)
            sub_traits = parse_traits_from_elements(flat_els, set())
            if not sub_traits:
                continue
            clean_name, sub_src = extract_source_code(raw_h2)
            sid, s_en = SUBRACE_ID_MAP.get(low_h2, (slugify(clean_name), clean_name))
            # Intro description inside hide-wrapper
            s_desc = ""
            for el in flat_els:
                if el.name == "p":
                    pt = norm_space(el.get_text(" ", strip=True))
                    if pt and not pt.startswith("Источник:") and not el.find(["strong", "b"]):
                        s_desc = pt
                        break
            if not s_desc:
                s_desc = sub_traits[0]["description"]

            asi_tr = next((t for t in sub_traits if "увеличение характеристик" in t["name"].lower() or t["name"].lower() == "звероподобный"), None)
            sub_asi = parse_ability_bonuses(asi_tr["description"]) if asi_tr else {}
            base_walk_hint = parse_speeds(base_traits, None).get("walk", 30)
            speed_traits = [t for t in sub_traits if not (sid == "tiefling-faerun" and t["name"].lower() == "крылатый")]
            sub_speeds = parse_speeds(speed_traits, {}, base_walk=base_walk_hint)
            sub_dv = parse_darkvision(sub_traits, 0)
            sub_aliases = sorted(set(SUBRACE_ALIAS_OVERRIDES.get(sid, [])) | set(sheet_sub_aliases.get(sid, set())) | {raw_h2, clean_name, s_en})

            sr_obj = {
                "id": sid,
                "name": clean_name,
                "nameEn": s_en,
                "description": s_desc,
                "abilityBonuses": sub_asi,
                "traits": sub_traits,
                "aliases": sub_aliases,
            }
            if sub_src:
                sr_obj["sourceBook"] = sub_src
            if sub_speeds:
                sr_obj["speeds"] = sub_speeds
            if sub_dv > 0:
                sr_obj["darkvision"] = sub_dv
            subraces.append(sr_obj)

            # Отдельная запись для Крылатого тифлинга (SCAG), если парсим Тифлинг Фаэруна
            if sid == "tiefling-faerun":
                winged_tr = next((t for t in sub_traits if t["name"].lower() == "крылатый"), None)
                if winged_tr:
                    w_aliases = sorted(set(SUBRACE_ALIAS_OVERRIDES.get("winged-tiefling", [])) | {"Крылатый тифлинг (SCAG)", "Winged Tiefling"})
                    subraces.append({
                        "id": "winged-tiefling",
                        "name": "Крылатый тифлинг (SCAG)",
                        "nameEn": "Winged Tiefling",
                        "sourceBook": "SCAG",
                        "description": winged_tr["description"],
                        "abilityBonuses": {},
                        "speeds": parse_speeds([winged_tr], {}),
                        "traits": [winged_tr],
                        "aliases": w_aliases,
                    })

    # Вычисляем базовые характеристики, размер, скорость, тёмное зрение, языки
    if entry["id"] == "dwarf":
        base_asi = {"ТЕЛ": 2}
    elif entry["id"] == "gnome":
        base_asi = {"ИНТ": 2}
    else:
        asi_tr = next((t for t in base_traits if "увеличение характеристик" in t["name"].lower()), None)
        base_asi = parse_ability_bonuses(asi_tr["description"]) if asi_tr else {}

    size_tr = next((t for t in base_traits if t["name"].lower() == "размер"), None)
    size_val = parse_size(size_tr["description"]) if size_tr else "Средний"

    speeds_val = parse_speeds(base_traits, {"walk": 30})
    dv_val = parse_darkvision(base_traits, 0)
    lang_tr = next((t for t in base_traits if t["name"].lower() in ("языки", "язык")), None)
    langs_val = parse_languages(lang_tr["description"]) if lang_tr else ["Общий"]

    # Собираем progression (уровни 2..20) из базы и всех подрас
    progression = extract_progression(base_traits, None, spell_lookup)
    for sr in subraces:
        progression.extend(extract_progression(sr["traits"], sr["id"], spell_lookup))
    progression.sort(key=lambda x: x["level"])

    aliases = set(SHEET_ALIAS_OVERRIDES.get(entry["id"], [])) | set((meta_race or {}).get("aliases") or [])
    aliases.update([name_ru, name_en])
    if entry["editionVariant"] == "mpmm":
        aliases.add(f"{name_ru} (MPMM)")
        aliases.add(f"{name_en} (MPMM)")
        aliases.add(re.sub(r"-mpmm$", "", entry["id"]))

    for sr in subraces:
        sr_choices = resolve_subrace_choices(meta_race, meta_subraces, sr["id"])
        if sr_choices:
            sr["choices"] = sr_choices

    category_val = resolve_category(entry, meta_race)
    race_choices = resolve_race_choices(entry, size_val, meta_race)

    race_obj: dict = {
        "id": entry["id"],
        "editionVariant": entry["editionVariant"],
        "category": category_val,
        "name": name_ru,
        "nameEn": name_en,
        "sourceBook": entry["sourceBook"],
        "source": source_full,
        "dndsuUrl": entry["url"],
        "size": size_val,
        "speeds": speeds_val,
        "darkvision": dv_val,
        "abilityBonuses": base_asi,
        "languages": langs_val,
        "aliases": sorted(a for a in aliases if a),
        "description": description,
        "traits": base_traits,
        "subraces": subraces,
        "progression": progression,
    }
    if race_choices:
        race_obj["choices"] = race_choices
    return race_obj


def strip_combat_fields(races: list[dict]) -> list[dict]:
    core = []
    for r in races:
        cr = dict(r)
        cr["traits"] = [{k: v for k, v in t.items() if k != "combat"} for t in r["traits"]]
        cr["subraces"] = [
            {**sr, "traits": [{k: v for k, v in t.items() if k != "combat"} for t in sr["traits"]]}
            for sr in r["subraces"]
        ]
        cr["progression"] = [{k: v for k, v in p.items() if k != "combat"} for p in r["progression"]]
        core.append(cr)
    return core


def main() -> None:
    args = sys.argv[1:]
    refresh = "--refresh" in args
    sheet_root = next((a for a in args if not a.startswith("-")), None)

    entries = ensure_cache(refresh=refresh)
    meta_races, meta_subraces = load_sheet_meta(sheet_root)
    spell_lookup = load_spell_lookup()
    races = [parse_race_page(e, meta_races, meta_subraces, spell_lookup) for e in entries]

    os.makedirs("data", exist_ok=True)
    with open("data/races.json", "w", encoding="utf-8") as f:
        json.dump(races, f, ensure_ascii=False, indent=1)
    core = strip_combat_fields(races)
    with open("data/races-core.json", "w", encoding="utf-8") as f:
        json.dump(core, f, ensure_ascii=False, indent=1)

    mpmm = sum(1 for r in races if r["editionVariant"] == "mpmm")
    legacy = sum(1 for r in races if r["editionVariant"] == "legacy")
    subs = sum(len(r["subraces"]) for r in races)
    progs = sum(len(r["progression"]) for r in races)
    print(f"Расы: {len(races)} (MPMM: {mpmm}, Legacy: {legacy}), подрас: {subs}, прогрессий: {progs}")


if __name__ == "__main__":
    main()

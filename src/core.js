// Лёгкая версия для сайта листа: заклинания без боевых параметров (в сборку клиента не попадают лишние данные)
import spells from "../data/spells-core.json" with { type: "json" };
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

/** Текущий активный потолок круга заклинаний (6–9 круги сохранены с hidden: true в ALL_CORE_SPELLS) */
export const MAX_ACTIVE_SPELL_LEVEL = 5;

/** Полный список core-заклинаний, включая скрытые (6–9 круги) */
export const ALL_CORE_SPELLS = spells;

/** Активные официальные core-заклинания (0–5 круги) */
export const CORE_SPELLS = spells.filter((s) => !s.hidden);
export { SPELL_ALIASES };

/** Заклинание без боевых параметров по названию, алиасу, id листа или старому id мастера (только активные 0–5 круги) */
export const findCoreSpell = createSpellFinder(CORE_SPELLS);

/** Поиск по всем core-заклинаниям, включая скрытые 6–9 круги */
export const findAnyCoreSpell = createSpellFinder(ALL_CORE_SPELLS);

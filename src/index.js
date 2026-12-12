import spells from "../data/spells.json" with { type: "json" };
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

/** Текущий активный потолок круга заклинаний (6–9 круги сохранены с hidden: true в ALL_SPELLS) */
export const MAX_ACTIVE_SPELL_LEVEL = 5;

/** Полный список заклинаний, включая скрытые (6–9 круги) */
export const ALL_SPELLS = spells;

/** Активные официальные заклинания (0–5 круги) */
export const SPELLS = spells.filter((s) => !s.hidden);
export { SPELL_ALIASES };

/** Заклинание по английскому названию, русскому названию, id листа или старому id мастера (только активные 0–5 круги) */
export const findSpell = createSpellFinder(SPELLS);

/** Поиск по всем заклинаниям, включая скрытые 6–9 круги */
export const findAnySpell = createSpellFinder(ALL_SPELLS);

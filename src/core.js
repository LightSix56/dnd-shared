// Лёгкая версия для сайта листа: заклинания без боевых параметров (в сборку клиента не попадают лишние данные)
import spells from "../data/spells-core.json" with { type: "json" };
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

export const CORE_SPELLS = spells;
export { SPELL_ALIASES };

/** Заклинание без боевых параметров по названию, алиасу, id листа или старому id мастера */
export const findCoreSpell = createSpellFinder(spells);

// Лёгкая версия для сайта листа: заклинания без боевых параметров (в сборку клиента не попадают лишние данные)
import { loadJson } from "./load-json.js";
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

const spells = loadJson("../data/spells-core.json");

export const CORE_SPELLS = spells;
export { SPELL_ALIASES };

/** Заклинание без боевых параметров по названию, алиасу, id листа или старому id мастера */
export const findCoreSpell = createSpellFinder(spells);

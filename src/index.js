import { loadJson } from "./load-json.js";
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

const spells = loadJson("../data/spells.json");

export const SPELLS = spells;
export { SPELL_ALIASES };

/** Заклинание по английскому названию, русскому названию, id листа или старому id мастера */
export const findSpell = createSpellFinder(spells);

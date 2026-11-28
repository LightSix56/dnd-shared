import spells from "../data/spells.json" with { type: "json" };
import { SPELL_ALIASES, createSpellFinder } from "./spell-search.js";

export const SPELLS = spells;
export { SPELL_ALIASES };

/** Заклинание по английскому названию, русскому названию, id листа или старому id мастера */
export const findSpell = createSpellFinder(spells);

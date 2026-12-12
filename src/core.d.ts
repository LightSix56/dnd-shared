import type { Spell } from "./index";

export type CoreSpell = Omit<Spell, "combat" | "combatSource" | "masterRecord">;
export const MAX_ACTIVE_SPELL_LEVEL: number;
export const ALL_CORE_SPELLS: CoreSpell[];
export const CORE_SPELLS: CoreSpell[];
export const SPELL_ALIASES: Record<string, string>;
export function findCoreSpell(query: string | null | undefined, opts?: { fuzzy?: boolean }): CoreSpell | undefined;
export function findAnyCoreSpell(query: string | null | undefined, opts?: { fuzzy?: boolean }): CoreSpell | undefined;

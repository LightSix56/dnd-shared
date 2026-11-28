export interface SRDMonster {
  id: string;
  name: string;
  nameRu?: string;
  nameEn?: string;
  type: "player" | "npc" | "enemy" | "companion";
  className: string;
  level?: number;
  cr?: string;
  size: "tiny" | "small" | "medium" | "large" | "huge" | "gargantuan";
  color: string;
  icon?: string;
  hpMax: number;
  ac: number;
  speed: number;
  dexMod?: number;
  initiativeMod?: number;
  attacksPerAction: number;
  abilityMods: Record<string, number>;
  saves?: Record<string, { prof: boolean; mod: number }>;
  profBonus: number;
  attacks: unknown[];
  spells: {
    slots: Record<string, unknown>;
    known: unknown[];
    [key: string]: unknown;
  };
  abilities: unknown[];
  [key: string]: unknown;
}

export interface MonsterSearchFilters {
  cr?: string;
  type?: string;
  size?: string;
}

export const MONSTERS: SRDMonster[];

export function findMonster(query: string | null | undefined): SRDMonster | undefined;
export function searchMonsters(
  query?: string,
  filters?: MonsterSearchFilters
): SRDMonster[];

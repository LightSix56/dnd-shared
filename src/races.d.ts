export interface SpeedProfile {
  walk: number;
  fly?: number;
  swim?: number;
  climb?: number;
  burrow?: number;
  flyNoHeavyOrMediumArmor?: boolean;
  flyNoHeavyArmor?: boolean;
}

export interface RaceTrait {
  id: string;
  name: string;
  nameEn?: string;
  description: string;
  minLevel?: number;
  combatRelevant: boolean;
  combat?: Record<string, unknown>;
}

export interface Subrace {
  id: string;
  name: string;
  nameEn: string;
  sourceBook?: string;
  description: string;
  abilityBonuses?: Record<string, number>;
  speeds?: Partial<SpeedProfile>;
  darkvision?: number;
  traits: RaceTrait[];
  aliases?: string[];
}

export interface RaceProgressionItem {
  level: number;
  traitId: string;
  name: string;
  description: string;
  subraceId?: string;
  spell?: { name: string; level: number };
}

export interface Race {
  id: string;
  editionVariant: "legacy" | "mpmm";
  name: string;
  nameEn: string;
  sourceBook: string;
  source: string;
  dndsuUrl: string;
  size: "Средний" | "Маленький" | "Средний или Маленький";
  speeds: SpeedProfile;
  darkvision: number;
  abilityBonuses: Record<string, number>;
  languages: string[];
  aliases: string[];
  description: string;
  traits: RaceTrait[];
  subraces: Subrace[];
  progression: RaceProgressionItem[];
}

export const RACES: Race[];
export function findRace(raceQuery: string, subraceQuery?: string): { race: Race; subrace?: Subrace } | undefined;

export type RaceCategory = "core" | "multiverse" | "setting" | "spelljammer" | "lineage";

export type MagicClass =
  | "wizard"
  | "druid"
  | "cleric"
  | "sorcerer"
  | "warlock"
  | "bard"
  | "artificer"
  | "any";

export type ToolCategory =
  | "artisan"
  | "musical"
  | "gaming"
  | "thieves"
  | "dwarf_tools"
  | "any";

export interface RaceCantripChoiceConfig {
  class?: MagicClass;
  spellOptions?: string[];
  count?: number;
  abilityChoice?: ("ИНТ" | "МДР" | "ХАР")[];
}

export interface RaceToolChoiceConfig {
  category?: ToolCategory;
  options?: string[];
  count?: number;
}

export interface RaceWeaponProfChoiceConfig {
  category?: "martial" | "simple" | "any";
  options?: string[];
  count?: number;
}

export interface RaceCustomFeatureOption {
  id: string;
  name: string;
  description: string;
}

export interface RaceCustomFeatureChoiceConfig {
  featureName: string;
  options: RaceCustomFeatureOption[];
}

export interface RaceChoicesConfig {
  hasFeat?: boolean;
  extraSkillsCount?: number;
  skillChoiceOptions?: string[];
  cantripChoice?: MagicClass | RaceCantripChoiceConfig;
  toolChoice?: ToolCategory | RaceToolChoiceConfig;
  sizeChoice?: ("Средний" | "Маленький")[];
  weaponProfChoice?: RaceWeaponProfChoiceConfig;
  extraLanguagesCount?: number;
  dragonAncestry?: boolean;
  customFeatureChoice?: RaceCustomFeatureChoiceConfig;
  isFlexibleASI?: boolean;
}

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
  choices?: RaceChoicesConfig;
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
  category: RaceCategory;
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
  choices?: RaceChoicesConfig;
}

export interface FindRaceOptions {
  preferVariant?: "legacy" | "mpmm";
  fuzzy?: boolean;
}

export const RACES: Race[];
export function findRace(
  raceQuery: string | null | undefined,
  subraceQuery?: string | null,
  opts?: FindRaceOptions
): { race: Race; subrace?: Subrace } | undefined;

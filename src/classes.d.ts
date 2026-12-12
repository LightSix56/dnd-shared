export type AbilityKeyRu = "СИЛ" | "ЛОВ" | "ТЕЛ" | "ИНТ" | "МДР" | "ХАР";

export interface SubclassFeature {
  level: number;
  name: string;
  description: string;
  hidden?: boolean;
  combat?: Record<string, unknown>;
}

export interface Subclass {
  id: string;
  name: string;
  nameEn: string;
  source?: string;
  description: string;
  features: SubclassFeature[];
  aliases?: string[];
  combat?: Record<string, unknown>;
}

export interface ClassEquipmentChoice {
  options: string[];
  defaultIndex?: number;
}

export interface ClassStartingEquipment {
  choices: ClassEquipmentChoice[];
  fixed: string[];
}

export interface ClassSpellcasting {
  ability: AbilityKeyRu | "";
  isCaster: boolean;
  isPactMagic: boolean;
  cantripsKnown: number;
  cantrips: string[];
  spellsAt1: string[];
}

export interface ClassData {
  id: string;
  name: string;
  nameEn: string;
  emoji: string;
  role: string;
  hitDieSize: number;
  primaryAbility: string;
  savingThrowProfs: AbilityKeyRu[];
  armorWeaponProfs: string;
  subclassLevel: number;
  subclassTitle: string;
  description: string;
  featuresAt1: string;
  startingEquipment?: ClassStartingEquipment;
  equipmentDefault: string;
  recommendedScores: Record<AbilityKeyRu, number>;
  spellcasting?: ClassSpellcasting;
  subclasses: Subclass[];
  aliases?: string[];
  combat?: Record<string, unknown>;
}

export interface FlatSubclassData {
  classId: string;
  className: string;
  id: string;
  name: string;
  nameEn: string;
  source: string;
  features: SubclassFeature[];
}

export interface FightingStyleOption {
  id: string;
  name: string;
  classes: string[];
  source: string;
  description: string;
  hidden?: boolean;
}

export interface MetamagicOption {
  id: string;
  name: string;
  source: string;
  description: string;
  hidden?: boolean;
}

export interface ClassChoiceOption {
  id: string;
  name: string;
  levelReq: number;
  description: string;
  hidden?: boolean;
}

export interface ClassOptionsCatalog {
  fightingStyles: FightingStyleOption[];
  metamagic: MetamagicOption[];
  artificerInfusions: ClassChoiceOption[];
  fighterManeuvers: ClassChoiceOption[];
  fighterRunes: ClassChoiceOption[];
  fighterArcaneShots: ClassChoiceOption[];
  fighterPsionicPowers: ClassChoiceOption[];
  monkElementalDisciplines: ClassChoiceOption[];
}

export const MAX_ACTIVE_CLASS_LEVEL: number;
export const ALL_CLASSES: ClassData[];
export const CLASSES: ClassData[];
export const SUBCLASSES: FlatSubclassData[];
export const CLASS_OPTIONS: ClassOptionsCatalog;
export const ALL_CLASS_OPTIONS: ClassOptionsCatalog;
export function findClass(query: string | null | undefined): ClassData | undefined;
export function findSubclass(
  classId: string | null | undefined,
  query: string | null | undefined
): Subclass | undefined;

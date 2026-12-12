import type {
  AbilityKeyRu,
  ClassChoiceOption,
  ClassData,
  ClassEquipmentChoice,
  ClassOptionsCatalog,
  ClassSpellcasting,
  ClassStartingEquipment,
  FightingStyleOption,
  MetamagicOption,
  Subclass,
  SubclassFeature,
} from "./classes";

export type {
  AbilityKeyRu,
  ClassChoiceOption,
  ClassEquipmentChoice,
  ClassOptionsCatalog,
  ClassSpellcasting,
  ClassStartingEquipment,
  FightingStyleOption,
  MetamagicOption,
};

export type CoreSubclassFeature = Omit<SubclassFeature, "combat">;
export type CoreSubclass = Omit<Subclass, "combat" | "features"> & {
  features: CoreSubclassFeature[];
};
export type CoreClass = Omit<ClassData, "combat" | "subclasses"> & {
  subclasses: CoreSubclass[];
};

export interface ClassFeatureEntry {
  name: string;
  description: string;
  isSubclassFeature?: boolean;
  optional?: boolean;
  source?: string;
  hidden?: boolean;
}

export interface ClassLevelProgression {
  hitDie: number;
  asiLevels: number[];
  subclassLevel: number;
  subclassFeatureLevels: number[];
  featuresByLevel: Record<string, ClassFeatureEntry[]>;
}

export type PactBoonType = "blade" | "tome" | "chain" | "talisman";

export interface InvocationDefinition {
  id: string;
  name: string;
  nameEn: string;
  levelReq: number;
  prerequisiteDescription?: string;
  pactReq?: PactBoonType;
  cantripReq?: string;
  description: string;
  hidden?: boolean;
}

export interface PactBoonDefinition {
  id: PactBoonType;
  name: string;
  nameEn: string;
  description: string;
  features: string[];
  specialOptions?: string[];
}

export type GenieKindId = "dao" | "djinni" | "efreeti" | "marid";

export interface GenieKindDefinition {
  id: GenieKindId;
  name: string;
  element: string;
  damageType: string;
  vesselType: string;
  spells: Record<number, string[]>;
}

export const MAX_ACTIVE_CLASS_LEVEL: number;
export const ALL_CORE_CLASSES: CoreClass[];
export const CORE_CLASSES: CoreClass[];
export const ALL_CLASS_PROGRESSION: Record<string, ClassLevelProgression>;
export const CLASS_PROGRESSION: Record<string, ClassLevelProgression>;
export const SUBCLASS_EXPANDED_SPELLS: Record<string, string[]>;
export const SUBCLASS_FULL_CLASS_SPELLS: Record<string, string>;
export const ALL_CLASS_OPTIONS: ClassOptionsCatalog;
export const CLASS_OPTIONS: ClassOptionsCatalog;
export const ALL_WARLOCK_INVOCATIONS: InvocationDefinition[];
export const WARLOCK_INVOCATIONS: InvocationDefinition[];
export const WARLOCK_PACT_BOONS: Record<PactBoonType, PactBoonDefinition>;
export const GENIE_KINDS: Record<GenieKindId, GenieKindDefinition>;
export const ALL_WARLOCK_MYSTIC_ARCANUM_SPELLS: Record<number, string[]>;
export const WARLOCK_MYSTIC_ARCANUM_SPELLS: Record<number, string[]>;

export function findCoreClass(query: string | null | undefined): CoreClass | undefined;
export function findCoreSubclass(
  classId: string | null | undefined,
  query: string | null | undefined
): CoreSubclass | undefined;

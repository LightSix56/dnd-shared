import type {
  AbilityKeyRu,
  ClassData,
  ClassEquipmentChoice,
  ClassSpellcasting,
  ClassStartingEquipment,
  Subclass,
  SubclassFeature,
} from "./classes";

export type {
  AbilityKeyRu,
  ClassEquipmentChoice,
  ClassSpellcasting,
  ClassStartingEquipment,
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

export const CORE_CLASSES: CoreClass[];
export const CLASS_PROGRESSION: Record<string, ClassLevelProgression>;
export const SUBCLASS_EXPANDED_SPELLS: Record<string, string[]>;
export const SUBCLASS_FULL_CLASS_SPELLS: Record<string, string>;
export const WARLOCK_INVOCATIONS: InvocationDefinition[];
export const WARLOCK_PACT_BOONS: Record<PactBoonType, PactBoonDefinition>;
export const GENIE_KINDS: Record<GenieKindId, GenieKindDefinition>;
export const WARLOCK_MYSTIC_ARCANUM_SPELLS: Record<number, string[]>;

export function findCoreClass(query: string | null | undefined): CoreClass | undefined;
export function findCoreSubclass(
  classId: string | null | undefined,
  query: string | null | undefined
): CoreSubclass | undefined;

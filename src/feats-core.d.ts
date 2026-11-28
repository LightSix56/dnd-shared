export type FeatCategory = "Черта" | "Классовое" | "Расовое" | "Прочее";

export interface CoreFeat {
  id: string;
  name: string;
  nameEn: string;
  category: FeatCategory;
  source?: string;
  prerequisite?: string;
  abilityBonus?: string;
  summary: string;
  description: string;
  dndsuUrl?: string;
}

export const CORE_FEATS: CoreFeat[];

export function findCoreFeat(query: string | null | undefined): CoreFeat | undefined;

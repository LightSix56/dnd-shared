export interface CoreBackgroundFeature {
  name: string;
  description: string;
}

export interface CoreBackgroundCharacteristics {
  personalityTraits: string[];
  ideals: string[];
  bonds: string[];
  flaws: string[];
}

export interface CoreBackgroundSkillChoices {
  choose: number;
  options: string[];
  description?: string;
}

export interface CoreBackground {
  id: string;
  name: string;
  nameEn: string;
  source?: string;
  description: string;
  skillProficiencies: string[];
  toolProficiencies: string[];
  languages: string[];
  equipment: string;
  startingGold: number;
  feature: CoreBackgroundFeature;
  suggestedCharacteristics?: CoreBackgroundCharacteristics;
  skillChoices?: CoreBackgroundSkillChoices;
}

export const CORE_BACKGROUNDS: CoreBackground[];

export function findCoreBackground(
  query: string | null | undefined
): CoreBackground | undefined;

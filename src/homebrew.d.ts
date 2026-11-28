import type { CoreRace } from "./races-core";
import type { ClassLevelProgression, CoreClass } from "./classes-core";

export interface HomebrewRace extends CoreRace {
  isHomebrew: true;
}

export interface HomebrewClass extends CoreClass {
  isHomebrew: true;
}

export interface BarbarianExploit {
  id: string;
  name: string;
  degree: 1 | 2 | 3 | 4 | 5;
  prerequisite?: string;
  description: string;
}

export interface HomebrewTrait {
  name: string;
  source: string;
  category: "Классовое" | "Расовое" | "Черта" | "Прочее";
  summary: string;
  description: string;
}

export const HOMEBREW_RACES: HomebrewRace[];
export const HOMEBREW_CLASSES: HomebrewClass[];
export const HOMEBREW_CLASS_PROGRESSION: Record<string, ClassLevelProgression>;
export const BARBARIAN_EXPLOITS: BarbarianExploit[];
export const ALTERNATE_BARBARIAN_TRAITS: HomebrewTrait[];

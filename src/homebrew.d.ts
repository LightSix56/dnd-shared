import type { CoreRace } from "./races-core";

export interface HomebrewRace extends CoreRace {
  isHomebrew: true;
}

export const HOMEBREW_RACES: HomebrewRace[];

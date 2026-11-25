import type { Race, RaceTrait, Subrace } from "./races";

export type CoreRaceTrait = Omit<RaceTrait, "combat">;
export type CoreSubrace = Omit<Subrace, "traits"> & { traits: CoreRaceTrait[] };
export type CoreRace = Omit<Race, "traits" | "subraces"> & {
  traits: CoreRaceTrait[];
  subraces: CoreSubrace[];
};

export const CORE_RACES: CoreRace[];

import type {
  FindRaceOptions,
  MagicClass,
  Race,
  RaceCantripChoiceConfig,
  RaceCategory,
  RaceChoicesConfig,
  RaceCustomFeatureChoiceConfig,
  RaceCustomFeatureOption,
  RaceProgressionItem,
  RaceToolChoiceConfig,
  RaceTrait,
  RaceWeaponProfChoiceConfig,
  SpeedProfile,
  Subrace,
  ToolCategory,
} from "./races";

export type {
  FindRaceOptions,
  MagicClass,
  RaceCantripChoiceConfig,
  RaceCategory,
  RaceChoicesConfig,
  RaceCustomFeatureChoiceConfig,
  RaceCustomFeatureOption,
  RaceProgressionItem,
  RaceToolChoiceConfig,
  RaceWeaponProfChoiceConfig,
  SpeedProfile,
  ToolCategory,
};

export type CoreRaceTrait = Omit<RaceTrait, "combat">;
export type CoreSubrace = Omit<Subrace, "traits"> & { traits: CoreRaceTrait[] };
export type CoreRace = Omit<Race, "traits" | "subraces"> & {
  traits: CoreRaceTrait[];
  subraces: CoreSubrace[];
};

export const CORE_RACES: CoreRace[];
export function findCoreRace(
  raceQuery: string | null | undefined,
  subraceQuery?: string | null,
  opts?: FindRaceOptions
): { race: CoreRace; subrace?: CoreSubrace } | undefined;

import races from "../data/races.json" with { type: "json" };
import { createRaceFinder } from "./race-search.js";

export const RACES = races;

/** Раса (и опционально подраса) по русскому/английскому названию, id или алиасу */
export const findRace = createRaceFinder(races);

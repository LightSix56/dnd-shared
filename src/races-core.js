// Лёгкая версия для сайта листа: расы без боевых параметров traits[*].combat
import races from "../data/races-core.json" with { type: "json" };
import { createRaceFinder } from "./race-search.js";

export const CORE_RACES = races;

/** Раса (без боевых параметров) по русскому/английскому названию, id или алиасу */
export const findCoreRace = createRaceFinder(races);

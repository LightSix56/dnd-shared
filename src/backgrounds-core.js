// Лёгкая версия для сайта листа: предыстории (без боевых параметров)
import backgrounds from "../data/backgrounds-core.json" with { type: "json" };
import { findExactByKeys } from "./stage4-search.js";

export const CORE_BACKGROUNDS = backgrounds;

/** Предыстория по id, русскому или английскому названию */
export function findCoreBackground(query) {
  return findExactByKeys(backgrounds, query, ["id", "name", "nameEn"]);
}

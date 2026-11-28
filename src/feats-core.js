// Лёгкая версия для сайта листа: черты и базовые классовые умения (без боевых параметров)
import feats from "../data/feats-core.json" with { type: "json" };
import { findExactByKeys } from "./stage4-search.js";

export const CORE_FEATS = feats;

/** Черта или базовое умение по id, русскому или английскому названию */
export function findCoreFeat(query) {
  return findExactByKeys(feats, query, ["id", "name", "nameEn"]);
}

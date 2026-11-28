// Общий справочник 15 состояний PHB / SRD (русские описания для листа + SRD для мастера)
import conditions from "../data/conditions.json" with { type: "json" };
import { findExactByKeys } from "./stage4-search.js";

export const CONDITIONS = conditions;

/** Состояние по id, русскому или английскому названию */
export function findCondition(query) {
  return findExactByKeys(conditions, query, ["id", "name", "nameEn"]);
}

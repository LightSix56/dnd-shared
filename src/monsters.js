// Монстры SRD (только для сайта мастера; сайт листа не должен импортировать этот модуль)
import monsters from "../data/monsters.json" with { type: "json" };
import { findExactByKeys, normText } from "./stage4-search.js";

export const MONSTERS = monsters;

/** Монстр SRD по точному id/name/nameRu/nameEn или вхождению в название */
export function findMonster(query) {
  const q = normText(query);
  if (!q) return undefined;
  const exact = findExactByKeys(monsters, query, ["id", "name", "nameRu", "nameEn"]);
  if (exact) return exact;
  return monsters.find(
    (m) =>
      normText(m.name).includes(q) ||
      normText(m.nameRu).includes(q) ||
      normText(m.nameEn).includes(q)
  );
}

/** Поиск монстров SRD по строке и фильтрам cr / type / size */
export function searchMonsters(query = "", filters) {
  const q = normText(query);
  const typeFilter = filters?.type ? normText(filters.type) : "";
  return monsters.filter((m) => {
    if (filters?.cr && m.cr !== filters.cr) return false;
    if (typeFilter && !normText(m.className).includes(typeFilter)) return false;
    if (filters?.size && m.size !== filters.size) return false;
    if (!q) return true;
    return (
      normText(m.name).includes(q) ||
      normText(m.nameRu).includes(q) ||
      normText(m.nameEn).includes(q) ||
      normText(m.className).includes(q)
    );
  });
}

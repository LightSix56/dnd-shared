import races from "../data/races.json" with { type: "json" };

export const RACES = races;

const norm = (s) =>
  String(s)
    .toLowerCase()
    .replace(/ё/g, "е")
    .replace(/’/g, "'")
    .replace(/\s+/g, " ")
    .trim();

const matchesQuery = (item, q) => {
  if (!q) return false;
  if (norm(item.id) === q || norm(item.name) === q || norm(item.nameEn) === q) return true;
  return (item.aliases ?? []).some((a) => norm(a) === q);
};

const findRaceEntry = (raceQuery) => {
  const q = norm(raceQuery);
  if (!q) return undefined;
  return (
    races.find((r) => norm(r.id) === q) ??
    races.find((r) => norm(r.name) === q || norm(r.nameEn) === q) ??
    races.find((r) => (r.aliases ?? []).some((a) => norm(a) === q)) ??
    races.find((r) => norm(r.name).startsWith(q) || norm(r.nameEn).startsWith(q))
  );
};

const findSubraceEntry = (race, subraceQuery) => {
  if (!subraceQuery || !race?.subraces?.length) return undefined;
  const q = norm(subraceQuery);
  return (
    race.subraces.find((s) => matchesQuery(s, q)) ??
    race.subraces.find((s) => norm(s.name).includes(q) || norm(s.nameEn).includes(q) || (s.aliases ?? []).some((a) => norm(a).includes(q)))
  );
};

/** Раса (и опционально подраса) по русскому/английскому названию, id или алиасу */
export function findRace(raceQuery, subraceQuery) {
  const race = findRaceEntry(raceQuery);
  if (!race) return undefined;
  const subrace = findSubraceEntry(race, subraceQuery);
  return subrace ? { race, subrace } : { race };
}

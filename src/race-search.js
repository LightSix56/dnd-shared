const norm = (s) =>
  String(s ?? "")
    .toLowerCase()
    .replace(/ё/g, "е")
    .replace(/’/g, "'")
    .replace(/\s+/g, " ")
    .trim();

function substringMatchScore(names, aliases, want) {
  let best = 0;
  for (const raw of names) {
    if (!raw) continue;
    const n = norm(raw);
    if (n && want.includes(n)) best = Math.max(best, n.length);
  }
  for (const raw of aliases ?? []) {
    const n = norm(raw);
    if (n.length >= 4 && want.includes(n)) best = Math.max(best, n.length);
  }
  return best;
}

function matchSubrace(race, subraceQuery) {
  const want = norm(subraceQuery);
  if (!want || !race?.subraces?.length) return undefined;

  const exact = race.subraces.find(
    (s) =>
      norm(s.id) === want ||
      norm(s.name) === want ||
      norm(s.nameEn) === want ||
      (s.aliases ?? []).some((a) => norm(a) === want)
  );
  if (exact) return exact;

  const subMatches = race.subraces
    .map((s) => ({
      s,
      score: substringMatchScore([s.name, s.nameEn], s.aliases, want),
    }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score);
  if (subMatches.length > 0) return subMatches[0].s;

  return race.subraces.find(
    (s) =>
      norm(s.name).startsWith(want) ||
      norm(s.nameEn).startsWith(want) ||
      (want.length >= 4 &&
        (norm(s.name).includes(want) ||
          norm(s.nameEn).includes(want) ||
          (s.aliases ?? []).some((a) => norm(a).includes(want))))
  );
}

/**
 * Создаёт функцию поиска расы (и опциональной подрасы) с разрешением коллизий Legacy vs MPMM.
 */
export function createRaceFinder(races) {
  return function findRace(raceQuery, subraceQuery, opts = {}) {
    const want = norm(raceQuery);
    if (!want) return undefined;

    const combinedQuery = `${raceQuery ?? ""} ${subraceQuery ?? ""}`;
    const explicitVariant = opts?.preferVariant;
    const wantsMpmm =
      explicitVariant === "mpmm" ||
      (explicitVariant !== "legacy" &&
        /\bmpmm\b|\(mpmm\)|-mpmm|мультивселен/i.test(combinedQuery));

    let candidates = races.filter(
      (r) =>
        norm(r.id) === want ||
        norm(r.name) === want ||
        norm(r.nameEn) === want ||
        (r.aliases ?? []).some((a) => norm(a) === want)
    );

    if (candidates.length === 0) {
      candidates = races.filter(
        (r) => substringMatchScore([r.id, r.name, r.nameEn], r.aliases, want) > 0
      );
    }

    if (candidates.length === 0) {
      candidates = races.filter(
        (r) => norm(r.name).startsWith(want) || norm(r.nameEn).startsWith(want)
      );
    }

    if (candidates.length === 0 && opts?.fuzzy && want.length >= 3) {
      candidates = races.filter(
        (r) =>
          norm(r.name).includes(want) ||
          norm(r.nameEn).includes(want) ||
          (r.aliases ?? []).some((a) => norm(a).includes(want))
      );
    }

    if (candidates.length === 0) return undefined;

    const sorted = [...candidates].sort((a, b) => {
      const aScore = substringMatchScore([a.id, a.name, a.nameEn], a.aliases, want);
      const bScore = substringMatchScore([b.id, b.name, b.nameEn], b.aliases, want);
      if (aScore !== bScore) return bScore - aScore;

      const aMpmm = a.editionVariant === "mpmm" || a.id.endsWith("-mpmm");
      const bMpmm = b.editionVariant === "mpmm" || b.id.endsWith("-mpmm");
      if (aMpmm !== bMpmm) return wantsMpmm ? (aMpmm ? -1 : 1) : aMpmm ? 1 : -1;

      if (subraceQuery) {
        const aHasSub = matchSubrace(a, subraceQuery) ? 1 : 0;
        const bHasSub = matchSubrace(b, subraceQuery) ? 1 : 0;
        if (aHasSub !== bHasSub) return bHasSub - aHasSub;
      }
      return 0;
    });

    const race = sorted[0];
    const subrace = matchSubrace(race, subraceQuery);
    return subrace ? { race, subrace } : { race };
  };
}

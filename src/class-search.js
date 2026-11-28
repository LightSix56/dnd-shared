const norm = (s) =>
  String(s ?? "")
    .toLowerCase()
    .replace(/ё/g, "е")
    .replace(/’/g, "'")
    .replace(/\s+/g, " ")
    .trim();

/**
 * Создаёт функции поиска класса и подкласса по id, русскому/английскому названию или алиасу.
 */
export function createClassFinder(classes) {
  function findClass(query) {
    const want = norm(query);
    if (!want) return undefined;

    const exact = classes.find(
      (c) =>
        norm(c.id) === want ||
        norm(c.name) === want ||
        norm(c.nameEn) === want ||
        (c.aliases ?? []).some((a) => norm(a) === want)
    );
    if (exact) return exact;

    return classes.find(
      (c) =>
        norm(c.name).startsWith(want) ||
        norm(c.nameEn).startsWith(want)
    );
  }

  function findSubclass(classQuery, query) {
    const want = norm(query);
    if (!want) return undefined;
    const cls = findClass(classQuery);
    if (!cls || !Array.isArray(cls.subclasses)) return undefined;

    const exact = cls.subclasses.find(
      (s) =>
        norm(s.id) === want ||
        norm(s.name) === want ||
        norm(s.nameEn) === want ||
        (s.aliases ?? []).some((a) => norm(a) === want)
    );
    if (exact) return exact;

    if (want.length >= 4) {
      return cls.subclasses.find(
        (s) =>
          norm(s.name).includes(want) ||
          norm(s.nameEn).includes(want) ||
          want.includes(norm(s.name)) ||
          (s.aliases ?? []).some((a) => norm(a).includes(want))
      );
    }
    return undefined;
  }

  return { findClass, findSubclass };
}

export const SPELL_ALIASES = {
  "защита от добра и зла": "защита от зла и добра",
  "рассеивание магии": "развеять магию",
  "развеять магию": "рассеивание магии",
  "сигнал тревоги": "тревога",
  "обнаружение мыслей": "чтение мыслей",
  "чтение мыслей": "обнаружение мыслей",
  "свобода перемещения": "свобода передвижения",
  "свобода передвижения": "свобода перемещения",
  "высшее восстановление": "улучшенное восстановление",
  "улучшенное восстановление": "высшее восстановление",
  "магическая стрела": "волшебная стрела",
  "исцеление ран": "лечение ран",
  "исцеляющее слово": "лечащее слово",
  "массовое исцеляющее слово": "множественное лечащее слово",
  "массовое исцеление ран": "множественное лечение ран",
  "духовные защитники": "духовные стражи",
  "контрзаклятье": "контрзаклинание",
  "ледяной шторм": "град",
  "гекс": "сглаз",
  "добряника": "ягодка",
  "жир": "осаление",
  "горящие руки": "огненные ладони",
  "громовая волна": "волна грома",
  "медленное падение": "падение пером",
  "полет": "полёт",
  "дверь между измерениями": "пространственная дверь",
  "палящая кара": "обжигающая кара",
  "оглушающая кара": "ошеломляющая кара",
  "магическое око": "магический глаз",
  "невидимый слуга": "невидимый слуга",
  "огненная стрела": "огненный снаряд",
  "мистический выстрел": "мистический заряд",
  "кислотные брызги": "брызги кислоты",
  "жалость к умирающим": "пощада умирающих",
  "танцующие огоньки": "пляшущие огоньки",
  "floating disk": "диск тензера",
  "tiny hut": "хижина леомунда",
  "hideous laughter": "жуткий смех таши",
  "acid arrow": "кислотная стрела мельфа",
  "black tentacles": "чёрные щупальца эварда",
  "arcane hand": "рука бигби",
  "resilient sphere": "упругая сфера отилюка",
  "freezing sphere": "ледяная сфера отилюка",
  "faithful hound": "верный пес морденкайнена",
  "private sanctum": "личное убежище морденкайнена",
  "telepathic bond": "телепатическая связь рэри",
  "secret chest": "потайной сундук леомунда",
  "instant summons": "мгновенное призвание дромиджа",
  "irresistible dance": "неудержимая пляска отто",
};

const norm = (s) =>
  String(s ?? "")
    .toLowerCase()
    .replace(/ё/g, "е")
    .replace(/’/g, "'")
    .replace(/\s+/g, " ")
    .trim();

export function createSpellFinder(spells) {
  const byEn = new Map(
    spells.flatMap((s) => [
      [norm(s.nameEn), s],
      ...(s.aliasesEn ?? []).map((n) => [norm(n), s]),
    ])
  );
  const byRu = new Map(spells.map((s) => [norm(s.name), s]));
  const byId = new Map(spells.map((s) => [s.id, s]));
  const byLegacy = new Map(
    spells.flatMap((s) => (s.legacyIds ?? []).map((id) => [id, s]))
  );

  const exact = (q) =>
    byEn.get(q) ?? byRu.get(q) ?? byId.get(q) ?? byLegacy.get(q);

  return function findSpell(query, { fuzzy = false } = {}) {
    if (!query) return undefined;
    const raw = String(query).trim();
    const q = norm(raw);
    if (!q) return undefined;

    const direct = exact(q) ?? byId.get(raw) ?? byLegacy.get(raw);
    if (direct) return direct;

    const cleanQ = q.replace(/^(?:заклинание|заговор)\s+/i, "");
    if (cleanQ !== q) {
      const byClean = exact(cleanQ);
      if (byClean) return byClean;
    }

    const alias = SPELL_ALIASES[q] ?? SPELL_ALIASES[cleanQ];
    if (alias) {
      const byAlias = exact(norm(alias));
      if (byAlias) return byAlias;
    }

    if (!fuzzy) return undefined;
    return spells.find(
      (s) => norm(s.name).includes(q) || norm(s.nameEn).includes(q)
    );
  };
}

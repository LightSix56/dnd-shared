import test from "node:test";
import assert from "node:assert/strict";
import { HOMEBREW_RACES } from "../src/homebrew.js";
import { RACES } from "../src/races.js";
import { CORE_RACES } from "../src/races-core.js";

test("HOMEBREW_RACES содержит Порождение Бедствия (scourgeborne) с 4 подрасами и флагом isHomebrew", () => {
  const s = HOMEBREW_RACES.find((r) => r.id === "scourgeborne");
  assert.ok(s);
  assert.equal(s.isHomebrew, true);
  assert.equal(s.name, "Порождение Бедствия");
  assert.equal(s.nameEn, "Scourgeborne");
  assert.equal(s.editionVariant, "homebrew");
  assert.equal(s.sourceBook, "HB");
  assert.equal(s.category, "setting");
  assert.deepEqual(s.speeds, { walk: 30 });
  assert.deepEqual(s.progression, []);
  assert.deepEqual(s.aliases, ["Порождение Бедствия", "Scourgeborne", "scourgeborne"]);
  assert.equal(s.subraces.length, 4);
  assert.deepEqual(
    s.subraces.map((sr) => sr.id),
    ["scourgeborne-belua", "scourgeborne-aranea", "scourgeborne-cervus", "scourgeborne-vespertilio"]
  );
  assert.equal(RACES.some((r) => r.id === "scourgeborne"), false);
  assert.equal(CORE_RACES.some((r) => r.id === "scourgeborne"), false);
});

test("scourgeborne и подрасы соответствуют схеме CoreRace (черты с id, combatRelevant: false и без combat; скорость cervus 40)", () => {
  const s = HOMEBREW_RACES.find((r) => r.id === "scourgeborne");
  assert.ok(s);
  assert.equal(s.size, "Средний");
  assert.equal(s.darkvision, 0);
  assert.deepEqual(s.abilityBonuses, { ТЕЛ: 1 });
  assert.deepEqual(s.languages, ["Общий"]);
  assert.deepEqual(s.choices, { extraLanguagesCount: 1 });
  assert.equal(typeof s.dndsuUrl, "string");
  assert.ok(s.traits.length > 0);
  for (const t of s.traits) {
    assert.ok(t.id && /^[a-z0-9-]+$/.test(t.id), `invalid trait id: ${t.id}`);
    assert.ok(t.name && t.description);
    assert.equal(t.combatRelevant, false);
    assert.equal("combat" in t, false);
  }

  for (const sr of s.subraces) {
    assert.ok(sr.id && sr.name && sr.nameEn && sr.description);
    assert.ok(Array.isArray(sr.traits) && sr.traits.length > 0);
    for (const t of sr.traits) {
      assert.ok(t.id && /^[a-z0-9-]+$/.test(t.id), `invalid subrace trait id: ${t.id}`);
      assert.ok(t.name && t.description);
      assert.equal(t.combatRelevant, false);
      assert.equal("combat" in t, false);
    }
  }

  const cervus = s.subraces.find((sr) => sr.id === "scourgeborne-cervus");
  assert.deepEqual(cervus?.speeds, { walk: 40 });
});

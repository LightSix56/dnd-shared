import test from "node:test";
import assert from "node:assert/strict";
import {
  HOMEBREW_RACES,
  HOMEBREW_CLASSES,
  HOMEBREW_CLASS_PROGRESSION,
  BARBARIAN_EXPLOITS,
  ALTERNATE_BARBARIAN_TRAITS,
} from "../src/homebrew.js";
import { RACES } from "../src/races.js";
import { CORE_RACES } from "../src/races-core.js";
import { CLASSES } from "../src/classes.js";
import { CORE_CLASSES, CLASS_PROGRESSION } from "../src/classes-core.js";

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

test("HOMEBREW_RACES содержит mousefolk (Мышинец) и ratfolk (Людокрыса) без попадания в официальные RACES", () => {
  assert.equal(RACES.length, 84);
  assert.equal(CORE_RACES.length, 84);
  assert.equal(HOMEBREW_RACES.length, 3);

  const mousefolk = HOMEBREW_RACES.find((r) => r.id === "mousefolk");
  assert.ok(mousefolk, "Missing mousefolk");
  assert.equal(mousefolk.isHomebrew, true);
  assert.equal(mousefolk.editionVariant, "homebrew");
  assert.equal(mousefolk.sourceBook, "HB");
  assert.equal(mousefolk.category, "setting");
  assert.equal(mousefolk.name, "Мышинец");
  assert.equal(mousefolk.nameEn, "Mousefolk");
  assert.equal(mousefolk.size, "Крошечный");
  assert.deepEqual(mousefolk.speeds, { walk: 20 });
  assert.equal(mousefolk.darkvision, 30);
  assert.deepEqual(mousefolk.abilityBonuses, { ЛОВ: 2 });
  assert.deepEqual(mousefolk.languages, ["Общий", "Мышиный"]);
  assert.deepEqual(mousefolk.progression, []);
  assert.equal(mousefolk.subraces.length, 3);
  assert.deepEqual(
    mousefolk.subraces.map((sr) => sr.id),
    ["field-mouse", "city-mouse", "rat-subrace"]
  );

  const fieldMouse = mousefolk.subraces.find((sr) => sr.id === "field-mouse");
  assert.deepEqual(fieldMouse?.speeds, { walk: 30 });
  assert.deepEqual(fieldMouse?.abilityBonuses, { ТЕЛ: 1 });
  assert.ok(fieldMouse?.traits.some((t) => t.name === "Быстроногие"));
  assert.ok(fieldMouse?.traits.some((t) => t.name === "Скрытные"));

  const cityMouse = mousefolk.subraces.find((sr) => sr.id === "city-mouse");
  assert.deepEqual(cityMouse?.abilityBonuses, { ИНТ: 1 });
  assert.ok(cityMouse?.traits.some((t) => t.name === "Цепкие лапы"));
  assert.ok(cityMouse?.traits.some((t) => t.name === "Верный спутник"));

  const ratSubrace = mousefolk.subraces.find((sr) => sr.id === "rat-subrace");
  assert.deepEqual(ratSubrace?.abilityBonuses, { СИЛ: 1 });
  assert.ok(ratSubrace?.traits.some((t) => t.name === "Отравители"));
  assert.ok(ratSubrace?.traits.some((t) => t.name === "Мастерство крюк-мышки"));

  const ratfolk = HOMEBREW_RACES.find((r) => r.id === "ratfolk");
  assert.ok(ratfolk, "Missing ratfolk");
  assert.equal(ratfolk.isHomebrew, true);
  assert.equal(ratfolk.editionVariant, "homebrew");
  assert.equal(ratfolk.sourceBook, "HB");
  assert.equal(ratfolk.category, "setting");
  assert.equal(ratfolk.name, "Людокрыса");
  assert.equal(ratfolk.nameEn, "Ratfolk");
  assert.equal(ratfolk.size, "Маленький");
  assert.equal(ratfolk.speeds.walk, 25);
  assert.equal(ratfolk.speeds.swim, 10);
  assert.equal(ratfolk.darkvision, 60);
  assert.deepEqual(ratfolk.abilityBonuses, { ЛОВ: 2, ИНТ: 1, СИЛ: -2 });
  assert.ok(ratfolk.aliases.includes("Крысолюд"));
  assert.deepEqual(ratfolk.languages, ["Общий"]);
  assert.deepEqual(ratfolk.subraces, []);
  assert.deepEqual(ratfolk.progression, []);

  for (const r of [mousefolk, ratfolk]) {
    assert.equal(RACES.some((x) => x.id === r.id), false);
    assert.equal(CORE_RACES.some((x) => x.id === r.id), false);
    assert.ok(r.traits.length > 0);
    for (const t of r.traits) {
      assert.ok(t.id && /^[a-z0-9-]+$/.test(t.id), `invalid trait id: ${t.id}`);
      assert.ok(t.name && t.description);
      assert.equal(t.combatRelevant, false);
      assert.equal("combat" in t, false);
    }
    for (const sr of r.subraces) {
      for (const t of sr.traits) {
        assert.ok(t.id && /^[a-z0-9-]+$/.test(t.id), `invalid subrace trait id: ${t.id}`);
        assert.ok(t.name && t.description);
        assert.equal(t.combatRelevant, false);
        assert.equal("combat" in t, false);
      }
    }
  }
});

test("HOMEBREW_CLASSES содержит alt-barbarian (19 подклассов), HOMEBREW_CLASS_PROGRESSION и BARBARIAN_EXPLOITS (ступени 1..5)", () => {
  assert.equal(CLASSES.length, 13);
  assert.equal(CORE_CLASSES.length, 13);
  assert.equal(CLASSES.some((c) => c.id === "alt-barbarian"), false);
  assert.equal(CORE_CLASSES.some((c) => c.id === "alt-barbarian"), false);
  assert.equal(CLASS_PROGRESSION["Альтернативный варвар"], undefined);

  assert.ok(Array.isArray(HOMEBREW_CLASSES));
  const altBarb = HOMEBREW_CLASSES.find((c) => c.id === "alt-barbarian");
  assert.ok(altBarb, "Missing alt-barbarian");
  assert.equal(altBarb.isHomebrew, true);
  assert.equal(altBarb.name, "Альтернативный варвар");
  assert.equal(altBarb.nameEn, "Alternate Barbarian");
  assert.equal(altBarb.hitDieSize, 12);
  assert.equal(altBarb.subclasses.length, 19);
  assert.ok(!("combat" in altBarb));
  for (const sc of altBarb.subclasses) {
    assert.ok(sc.id && sc.name && sc.nameEn);
    assert.ok(!("combat" in sc));
    assert.ok(Array.isArray(sc.features) && sc.features.length > 0);
    for (const f of sc.features) {
      assert.ok(!("combat" in f));
    }
  }

  const prog = HOMEBREW_CLASS_PROGRESSION["Альтернативный варвар"];
  assert.ok(prog, "Missing progression for Альтернативный варвар");
  assert.equal(prog.hitDie, 12);
  assert.equal(prog.subclassLevel, 3);
  assert.ok(Array.isArray(prog.asiLevels) && prog.asiLevels.length === 5);
  assert.deepEqual(prog.subclassFeatureLevels, [3, 6, 10, 14]);
  assert.ok(prog.featuresByLevel?.["1"]?.length > 0);
  assert.ok(prog.featuresByLevel?.["20"]?.length > 0);

  assert.ok(Array.isArray(BARBARIAN_EXPLOITS) && BARBARIAN_EXPLOITS.length > 0);
  const degrees = new Set(BARBARIAN_EXPLOITS.map((e) => e.degree));
  assert.deepEqual([...degrees].sort((a, b) => a - b), [1, 2, 3, 4, 5]);
  for (const ex of BARBARIAN_EXPLOITS) {
    assert.ok(ex.id && ex.name && ex.description);
    assert.ok([1, 2, 3, 4, 5].includes(ex.degree));
  }
});


test("ALTERNATE_BARBARIAN_TRAITS содержит черты Альтернативного варвара и Пути берсерка", () => {
  assert.ok(Array.isArray(ALTERNATE_BARBARIAN_TRAITS));
  assert.ok(ALTERNATE_BARBARIAN_TRAITS.length >= 20);
  const names = new Set(ALTERNATE_BARBARIAN_TRAITS.map((t) => t.name));
  assert.ok(names.has("Ярость"));
  assert.ok(names.has("Безрассудная атака"));
  assert.ok(names.has("Неистовство"));
  for (const t of ALTERNATE_BARBARIAN_TRAITS) {
    assert.ok(t.name && t.source && t.category && t.summary && t.description);
    assert.ok(!("combat" in t) && !("masterRecord" in t));
  }
});

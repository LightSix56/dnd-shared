import test from "node:test";
import assert from "node:assert/strict";
import { ALL_SPELLS, MAX_ACTIVE_SPELL_LEVEL, SPELLS, findSpell, findAnySpell } from "../src/index.js";

test("в библиотеке 402 активных заклинания 0–5 кругов и 525 всего (6–9 круги скрыты в ALL_SPELLS)", () => {
  assert.equal(MAX_ACTIVE_SPELL_LEVEL, 5);
  assert.equal(SPELLS.length, 402);
  assert.equal(ALL_SPELLS.length, 525);
  assert.ok(SPELLS.every((s) => s.level <= MAX_ACTIVE_SPELL_LEVEL && !s.hidden));
  assert.equal(new Set(ALL_SPELLS.map((s) => s.id)).size, ALL_SPELLS.length);
});

test("у каждого заклинания есть русское и английское название, уровень и описание", () => {
  for (const s of ALL_SPELLS) {
    assert.ok(s.name && s.nameEn, s.id);
    assert.ok(Number.isInteger(s.level) && s.level >= 0 && s.level <= 9, s.id);
    assert.ok(s.description, s.id);
  }
});

test("боевые параметры сохранены у всех 502 заклинаний мастера (382 активных 0–5 кругов)", () => {
  assert.equal(ALL_SPELLS.filter((s) => s.combat).length, 502);
  assert.equal(SPELLS.filter((s) => s.combat).length, 382);
});

test("поиск по английскому, русскому названию, id листа и старому id мастера", () => {
  const fb = findSpell("Fireball");
  assert.ok(fb?.combat);
  assert.equal(findSpell(fb.name), fb);
  assert.equal(findSpell(fb.id), fb);
  assert.equal(findSpell(fb.legacyIds[0]), fb);
});

test("SRD-заклинания с другим названием находятся (Acid Arrow = Melf's Acid Arrow)", () => {
  assert.equal(findSpell("Acid Arrow"), findSpell("Melf's Acid Arrow"));
  assert.ok(findSpell("Acid Arrow").combat);
});

test("masterRecord есть у каждого заклинания с боевыми параметрами и номера не повторяются", () => {
  const withCombat = SPELLS.filter((s) => s.combat);
  assert.ok(withCombat.every((s) => s.masterRecord && s.legacyIds?.length === 1));
  for (const src of ["srd", "expanded"]) {
    const orders = withCombat.filter((s) => s.combatSource === src).map((s) => s.masterRecord.order);
    assert.equal(new Set(orders).size, orders.length);
  }
});

test("порядок записей — как в компендиуме листа: сначала заговоры, затем уровни по возрастанию", () => {
  const levels = SPELLS.map((s) => s.level);
  assert.deepEqual(levels, [...levels].sort((a, b) => a - b));
});

test("лёгкая версия для листа: те же заклинания в том же порядке, без боевых полей", async () => {
  const { CORE_SPELLS } = await import("../src/core.js");
  assert.deepEqual(CORE_SPELLS.map((s) => s.id), SPELLS.map((s) => s.id));
  assert.ok(CORE_SPELLS.every((s) => !("combat" in s) && !("masterRecord" in s) && !("combatSource" in s)));
});

test("findSpell и findCoreSpell поддерживают SPELL_ALIASES, ё/е и префикс 'заклинание'", async () => {
  const { SPELL_ALIASES: indexAliases } = await import("../src/index.js");
  const { CORE_SPELLS, findCoreSpell, SPELL_ALIASES } = await import("../src/core.js");
  assert.equal(indexAliases, SPELL_ALIASES);
  assert.ok(Object.keys(SPELL_ALIASES).length >= 30);
  const dispel = findSpell("развеять магию");
  assert.equal(dispel?.name, "Рассеивание магии");
  assert.equal(findSpell("рассеивание магии")?.id, dispel?.id);
  assert.equal(findSpell("магическая стрела")?.name, "Волшебная стрела");
  assert.equal(findCoreSpell("заклинание Развеять магию")?.id, dispel?.id);
  assert.equal(findCoreSpell("заговор Огненный снаряд")?.nameEn, "Fire Bolt");
  assert.equal(findCoreSpell("полет")?.name, "Полёт");
  assert.equal(findCoreSpell("Огненный шар", { fuzzy: true })?.nameEn, "Fireball");
  assert.ok(!("combat" in findCoreSpell("Огненный шар")));
  assert.equal(CORE_SPELLS.length, SPELLS.length);
  assert.equal(findSpell(""), undefined);
  assert.equal(findCoreSpell(null), undefined);
  assert.equal(findSpell("заклинание 205-fireball")?.nameEn, "Fireball");
  assert.equal(findCoreSpell("заклинание Огненного шар", { fuzzy: true }), undefined);
  assert.equal(findCoreSpell("заклинание Огненный ш", { fuzzy: true })?.nameEn, "Fireball");
});

test("каждый алиас и целевое название в SPELL_ALIASES резолвятся в заклинание", async () => {
  const { findCoreSpell, findAnyCoreSpell, SPELL_ALIASES } = await import("../src/core.js");
  for (const [alias, target] of Object.entries(SPELL_ALIASES)) {
    const byAlias = findAnySpell(alias);
    const byTarget = findAnySpell(target);
    const coreByAlias = findAnyCoreSpell(alias);
    assert.ok(byTarget, `Target not found for ${alias} -> ${target}`);
    assert.ok(byAlias, `Alias not found: ${alias}`);
    assert.ok(coreByAlias, `Core alias not found: ${alias}`);
    assert.equal(byAlias.id, byTarget.id, `${alias} -> ${target}`);
    assert.equal(coreByAlias.id, byTarget.id, `core ${alias} -> ${target}`);
    if (!byTarget.hidden) {
      assert.equal(findSpell(alias)?.id, byTarget.id, `active ${alias} -> ${target}`);
      assert.equal(findCoreSpell(alias)?.id, byTarget.id, `active core ${alias} -> ${target}`);
    }
  }
});

import test from "node:test";
import assert from "node:assert/strict";
import { findCoreSpell, findAnyCoreSpell } from "../src/core.js";
import { CORE_RACES } from "../src/races-core.js";
import {
  ALL_CORE_CLASSES,
  CORE_CLASSES,
  SUBCLASS_EXPANDED_SPELLS,
  ALL_WARLOCK_MYSTIC_ARCANUM_SPELLS,
} from "../src/classes-core.js";

const LEGACY_EXPANDED_SPELL_ALIASES = new Set([
  "фейский странник",
  "магия аберраций",
  "магия механизма",
]);

test("все заклинания в SUBCLASS_EXPANDED_SPELLS, Mystic Arcanum и стартовых списках классов резолвятся", () => {
  for (const [subKey, spells] of Object.entries(SUBCLASS_EXPANDED_SPELLS)) {
    for (const spName of spells) {
      const found = findCoreSpell(spName);
      assert.ok(found, `SUBCLASS_EXPANDED_SPELLS[${subKey}]: unresolved "${spName}"`);
      assert.equal(found.name, spName, `SUBCLASS_EXPANDED_SPELLS[${subKey}]: non-canonical "${spName}" -> "${found.name}"`);
    }
  }

  for (const [circle, spells] of Object.entries(ALL_WARLOCK_MYSTIC_ARCANUM_SPELLS)) {
    const expectedLevel = Number(circle);
    for (const spName of spells) {
      const found = findAnyCoreSpell(spName);
      assert.ok(found, `Mystic Arcanum L${circle}: unresolved "${spName}"`);
      assert.equal(found.name, spName, `Mystic Arcanum L${circle}: non-canonical "${spName}"`);
      assert.equal(found.level, expectedLevel, `Mystic Arcanum L${circle}: "${spName}" has level ${found.level}`);
    }
  }

  for (const cls of CORE_CLASSES) {
    if (!cls.spellcasting) continue;
    for (const spName of [...cls.spellcasting.cantrips, ...cls.spellcasting.spellsAt1]) {
      const found = findCoreSpell(spName);
      assert.ok(found, `${cls.id}.spellcasting: unresolved "${spName}"`);
      assert.equal(found.name, spName, `${cls.id}.spellcasting: non-canonical "${spName}"`);
    }
  }
});

test("каждый ключ SUBCLASS_EXPANDED_SPELLS (кроме легаси-алиасов) соответствует подклассу из CORE_CLASSES", () => {
  const allSubNames = CORE_CLASSES.flatMap((c) => c.subclasses.map((s) => s.name.toLowerCase()));
  for (const key of Object.keys(SUBCLASS_EXPANDED_SPELLS)) {
    if (LEGACY_EXPANDED_SPELL_ALIASES.has(key.toLowerCase())) continue;
    const k = key.toLowerCase();
    const matched = allSubNames.some((n) => n === k || n.includes(k) || k.includes(n));
    assert.ok(matched, `Unmatched SUBCLASS_EXPANDED_SPELLS key: "${key}"`);
  }
});

test("у всех рас в CORE_RACES непустое описание и у banneret умение 15 ур. сохранено в ALL_CORE_CLASSES", () => {
  for (const r of CORE_RACES) {
    assert.ok(r.description && r.description.trim().length > 0, `Empty description on race ${r.id}`);
  }
  const fighter = ALL_CORE_CLASSES.find((c) => c.id === "fighter");
  const banneret = fighter?.subclasses.find((s) => s.id === "banneret");
  assert.ok(banneret?.features.some((f) => f.level === 15 && f.hidden), "Banneret level 15 feature must be preserved as hidden");
});

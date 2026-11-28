import test from "node:test";
import assert from "node:assert/strict";
import {
  CLASSES,
  SUBCLASSES,
  findClass,
  findSubclass,
} from "../src/classes.js";
import {
  CORE_CLASSES,
  CLASS_PROGRESSION,
  SUBCLASS_EXPANDED_SPELLS,
  SUBCLASS_FULL_CLASS_SPELLS,
  WARLOCK_INVOCATIONS,
  WARLOCK_PACT_BOONS,
  GENIE_KINDS,
  WARLOCK_MYSTIC_ARCANUM_SPELLS,
  findCoreClass,
  findCoreSubclass,
} from "../src/classes-core.js";

const OFFICIAL_CLASS_IDS = [
  "barbarian",
  "bard",
  "cleric",
  "druid",
  "fighter",
  "monk",
  "paladin",
  "ranger",
  "rogue",
  "sorcerer",
  "warlock",
  "wizard",
  "artificer",
];

const OFFICIAL_CLASS_NAMES_RU = [
  "Варвар",
  "Бард",
  "Жрец",
  "Друид",
  "Воин",
  "Монах",
  "Паладин",
  "Следопыт",
  "Плут",
  "Чародей",
  "Колдун",
  "Волшебник",
  "Изобретатель",
];

test("в библиотеке 13 официальных классов (без alt-barbarian) с уникальными id", () => {
  assert.equal(CLASSES.length, 13);
  assert.equal(new Set(CLASSES.map((c) => c.id)).size, 13);
  assert.equal(CLASSES.find((c) => c.id === "alt-barbarian"), undefined);
  for (const id of OFFICIAL_CLASS_IDS) {
    assert.ok(CLASSES.some((c) => c.id === id), `Missing class ${id}`);
  }
});

test("SUBCLASSES содержит >= 118 подклассов, включая banneret, graviturgy и lunar-sorcery", () => {
  assert.ok(SUBCLASSES.length >= 118, `Expected >= 118 subclasses, got ${SUBCLASSES.length}`);

  const fighterSubs = SUBCLASSES.filter((s) => s.classId === "fighter");
  assert.equal(fighterSubs.length, 10);
  const banneret = fighterSubs.find((s) => s.id === "banneret");
  assert.ok(banneret, "Missing fighter banneret");
  assert.equal(banneret.name, "Рыцарь Пурпурного дракона");
  assert.ok(banneret.features.length >= 4);

  const graviturgy = SUBCLASSES.find((s) => s.classId === "wizard" && s.id === "graviturgy");
  assert.ok(graviturgy, "Missing wizard graviturgy");
  assert.deepEqual(
    graviturgy.features.map((f) => f.level),
    [2, 6, 10, 14]
  );

  const lunar = SUBCLASSES.find((s) => s.classId === "sorcerer" && s.id === "lunar-sorcery");
  assert.ok(lunar, "Missing sorcerer lunar-sorcery");
  assert.ok(lunar.features.some((f) => f.level === 1));
  assert.ok(lunar.features.some((f) => f.level === 6));
  assert.ok(lunar.features.some((f) => f.level === 14));
  assert.ok(lunar.features.some((f) => f.level === 18));
});

test("SUBCLASSES имеет точный формат для class-defs.ts (classId, className, id, name, nameEn, source, features)", () => {
  const seen = new Set();
  for (const sc of SUBCLASSES) {
    assert.ok(sc.classId && sc.className, `Missing classId/className on ${sc.id}`);
    assert.ok(sc.id && sc.name && sc.nameEn, `Missing id/name/nameEn on ${sc.classId}/${sc.id}`);
    assert.equal(typeof sc.source, "string", `Source must be string on ${sc.classId}/${sc.id}`);
    assert.ok(Array.isArray(sc.features) && sc.features.length > 0, `Empty features on ${sc.classId}/${sc.id}`);
    const key = `${sc.classId}/${sc.id}`;
    assert.ok(!seen.has(key), `Duplicate subclass ${key}`);
    seen.add(key);
  }
});

test("у каждого класса, подкласса и умения непустые id/name/description без остаточного HTML", () => {
  const htmlTagRe = /<[a-z/][^>]*>/i;
  for (const c of CLASSES) {
    assert.ok(c.id && c.name && c.nameEn && c.description, `Class missing fields: ${c.id}`);
    assert.ok(!htmlTagRe.test(c.description), `Class ${c.id} has leftover HTML`);
    assert.ok(Array.isArray(c.subclasses) && c.subclasses.length > 0, `Class ${c.id} has no subclasses`);
    for (const s of c.subclasses) {
      assert.ok(s.id && s.name && s.nameEn && s.description, `Subclass ${c.id}/${s.id} missing fields`);
      assert.ok(!htmlTagRe.test(s.description), `Subclass ${c.id}/${s.id} description has leftover HTML`);
      assert.ok(Array.isArray(s.features) && s.features.length > 0, `Subclass ${c.id}/${s.id} has no features`);
      for (const f of s.features) {
        assert.ok(Number.isInteger(f.level) && f.level >= 1 && f.level <= 20, `${c.id}/${s.id}/${f.name} invalid level`);
        assert.ok(f.name && f.description, `${c.id}/${s.id} feature missing name/description`);
        assert.ok(!htmlTagRe.test(f.description), `${c.id}/${s.id}/${f.name} has leftover HTML`);
      }
    }
  }
});

test("findClass и findSubclass находят классы и подклассы по id, русскому и английскому названию", () => {
  assert.equal(findClass("Варвар")?.id, "barbarian");
  assert.equal(findClass("barbarian")?.id, "barbarian");
  assert.equal(findClass("Wizard")?.id, "wizard");

  assert.equal(findSubclass("fighter", "banneret")?.id, "banneret");
  assert.equal(findSubclass("Воин", "Рыцарь Пурпурного дракона")?.id, "banneret");
  assert.equal(findSubclass("wizard", "Гравитургия")?.id, "graviturgy");
  assert.equal(findSubclass("wizard", "Магия гравитургии")?.id, "graviturgy");
  assert.equal(findSubclass("sorcerer", "Лунное чародейство")?.id, "lunar-sorcery");
  assert.equal(findSubclass("sorcerer", "Lunar Sorcery")?.id, "lunar-sorcery");
  assert.equal(findClass(null), undefined);
  assert.equal(findSubclass("wizard", ""), undefined);
});

test("CORE_CLASSES содержит конструкторские поля и не содержит поле combat", () => {
  assert.deepEqual(
    CORE_CLASSES.map((c) => c.id),
    CLASSES.map((c) => c.id)
  );
  for (const c of CORE_CLASSES) {
    assert.ok(!("combat" in c), `${c.id} has combat`);
    assert.ok(c.emoji && c.role, `${c.id} missing emoji/role`);
    assert.ok(typeof c.hitDieSize === "number" && c.hitDieSize >= 6, `${c.id} invalid hitDieSize`);
    assert.ok(c.primaryAbility, `${c.id} missing primaryAbility`);
    assert.ok(Array.isArray(c.savingThrowProfs) && c.savingThrowProfs.length === 2, `${c.id} invalid savingThrowProfs`);
    assert.ok(c.startingEquipment && Array.isArray(c.startingEquipment.choices), `${c.id} missing startingEquipment`);
    assert.ok(c.recommendedScores && typeof c.recommendedScores === "object", `${c.id} missing recommendedScores`);
    assert.ok(Array.isArray(c.subclasses) && c.subclasses.length > 0, `${c.id} missing subclasses`);
    for (const s of c.subclasses) {
      assert.ok(!("combat" in s), `${c.id}/${s.id} has combat`);
      for (const f of s.features) {
        assert.ok(!("combat" in f), `${c.id}/${s.id}/${f.name} has combat`);
      }
    }
  }
  assert.equal(findCoreClass("Волшебник")?.id, "wizard");
  assert.equal(findCoreSubclass("Воин", "banneret")?.id, "banneret");
});

test("CLASS_PROGRESSION, WARLOCK_*, SUBCLASS_*_SPELLS заполнены для всех 13 официальных классов", () => {
  assert.equal(Object.keys(CLASS_PROGRESSION).length, 13);
  assert.equal(CLASS_PROGRESSION["Альтернативный варвар"], undefined);
  for (const name of OFFICIAL_CLASS_NAMES_RU) {
    const prog = CLASS_PROGRESSION[name];
    assert.ok(prog, `Missing progression for ${name}`);
    assert.ok(typeof prog.hitDie === "number", `${name} hitDie`);
    assert.ok(Array.isArray(prog.asiLevels) && prog.asiLevels.length >= 5, `${name} asiLevels`);
    assert.ok(typeof prog.subclassLevel === "number", `${name} subclassLevel`);
    assert.ok(Array.isArray(prog.subclassFeatureLevels), `${name} subclassFeatureLevels`);
    assert.ok(prog.featuresByLevel && prog.featuresByLevel["1"]?.length > 0, `${name} level 1 features`);
  }

  assert.ok(WARLOCK_INVOCATIONS.length >= 45, `Expected >= 45 invocations, got ${WARLOCK_INVOCATIONS.length}`);
  assert.ok(WARLOCK_PACT_BOONS.blade && WARLOCK_PACT_BOONS.tome && WARLOCK_PACT_BOONS.chain && WARLOCK_PACT_BOONS.talisman);
  assert.ok(GENIE_KINDS.dao && GENIE_KINDS.djinni && GENIE_KINDS.efreeti && GENIE_KINDS.marid);
  assert.ok(WARLOCK_MYSTIC_ARCANUM_SPELLS[6]?.length > 0 && WARLOCK_MYSTIC_ARCANUM_SPELLS[9]?.length > 0);

  assert.ok(Object.keys(SUBCLASS_EXPANDED_SPELLS).length >= 30);
  assert.ok(Object.keys(SUBCLASS_FULL_CLASS_SPELLS).length >= 3);
});

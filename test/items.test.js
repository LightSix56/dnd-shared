import test from "node:test";
import assert from "node:assert/strict";
import {
  WEAPONS,
  SRD_WEAPONS,
  ITEMS,
  POTIONS,
  findWeapon,
  findItem,
} from "../src/items.js";
import {
  CORE_WEAPONS,
  CORE_ITEMS,
  CORE_POTIONS,
  findCoreWeapon,
  findCoreItem,
} from "../src/items-core.js";

const FORBIDDEN_CORE_KEYS = ["combat", "combatSource", "masterRecord", "monsters"];

function assertNoForbiddenKeys(obj, ctx) {
  if (Array.isArray(obj)) {
    obj.forEach((v, i) => assertNoForbiddenKeys(v, `${ctx}[${i}]`));
    return;
  }
  if (obj && typeof obj === "object") {
    for (const key of Object.keys(obj)) {
      assert.ok(
        !FORBIDDEN_CORE_KEYS.includes(key),
        `Forbidden key "${key}" found in ${ctx}`
      );
      assertNoForbiddenKeys(obj[key], `${ctx}.${key}`);
    }
  }
}

test("CORE_WEAPONS и WEAPONS содержат по 37 оружий PHB, а core-данные не содержат боевых/мастер-ключей", () => {
  assert.equal(CORE_WEAPONS.length, 37);
  assert.equal(WEAPONS.length, 37);
  assert.deepEqual(
    CORE_WEAPONS.map((w) => w.name),
    WEAPONS.map((w) => w.name)
  );

  assertNoForbiddenKeys(CORE_WEAPONS, "CORE_WEAPONS");
  assertNoForbiddenKeys(CORE_ITEMS, "CORE_ITEMS");
  assertNoForbiddenKeys(CORE_POTIONS, "CORE_POTIONS");

  for (const w of WEAPONS) {
    assert.ok(w.name && w.nameEn, `Missing name/nameEn on ${w.name}`);
    assert.ok(w.combat && typeof w.combat === "object", `Missing combat on ${w.name}`);
    assert.ok(w.masterRecord && typeof w.masterRecord === "object", `Missing masterRecord on ${w.name}`);
    assert.ok(Number.isInteger(w.masterRecord.order), `Missing masterRecord.order on ${w.name}`);
  }
});

test("SRD_WEAPONS точно восстанавливает 37 записей equipment.json в исходном порядке", () => {
  assert.ok(SRD_WEAPONS.length >= 37);
  assert.equal(SRD_WEAPONS.length, 37);
  assert.deepEqual(
    SRD_WEAPONS.map((w) => w.id),
    Array.from({ length: 37 }, (_, i) => `wep_${i + 1}`)
  );

  for (const w of SRD_WEAPONS) {
    assert.ok(w.id && w.name && w.nameEn, `Missing id/name/nameEn on ${w.id}`);
    assert.ok(w.kind === "melee" || w.kind === "ranged", `Invalid kind on ${w.id}`);
    assert.equal(typeof w.attackBonus, "number", `Invalid attackBonus on ${w.id}`);
    assert.ok(Array.isArray(w.damage) && w.damage.length > 0, `Invalid damage on ${w.id}`);
    assert.equal(typeof w.rangeNormal, "number", `Invalid rangeNormal on ${w.id}`);
    assert.equal(typeof w.finesse, "boolean", `Invalid finesse on ${w.id}`);
    assert.equal(typeof w.versatile, "boolean", `Invalid versatile on ${w.id}`);
    assert.equal(typeof w.actionCost, "string", `Invalid actionCost on ${w.id}`);
    assert.ok(w.category === "Simple" || w.category === "Martial", `Invalid category on ${w.id}`);
    assert.ok(!("order" in w), `Unexpected order key on SRD_WEAPONS entry ${w.id}`);
  }

  const maul = SRD_WEAPONS.find((w) => w.nameEn === "Maul");
  assert.equal(maul?.id, "wep_23");
  assert.equal(maul?.name, "Молот");
  const lance = SRD_WEAPONS.find((w) => w.nameEn === "Lance");
  assert.equal(lance?.id, "wep_21");
});

test("findCoreWeapon, findWeapon, findCoreItem и findItem находят оружие и предметы по префиксам, ё/е, алиасам и основе", () => {
  assert.equal(findCoreWeapon("2 ручных топора")?.name, "Ручной топор");
  assert.equal(findCoreWeapon("Длинное копьё")?.damageDice, "1d12");
  assert.equal(findCoreWeapon("длинное копье")?.specialGrip, "lance");
  assert.equal(findCoreWeapon("легкий арбалет")?.name, "Арбалет, лёгкий");
  assert.equal(findCoreWeapon("Кувалда")?.nameEn, "Maul");
  assert.equal(findWeapon("Crossbow, heavy")?.masterRecord?.id, "wep_35");
  assert.equal(findWeapon("wep_26")?.name, "Рапира");
  assert.equal(findCoreWeapon(""), undefined);
  assert.equal(findWeapon(null), undefined);

  assert.equal(findCoreItem("Кожаный доспех")?.armor?.baseAC, 11);
  assert.equal(findItem("Щит")?.armor?.baseAC, 2);
  assert.equal(findCoreItem("Thieves' Tools")?.category, "Инструмент");
  assert.equal(findItem("Набор вора")?.nameEn, "Thieves' Tools");
  assert.equal(findItem("Длинный меч")?.weapon?.damageDice, "1d8");
  assert.equal(findCoreItem(""), undefined);

  assert.ok(ITEMS.length >= 20);
  assert.deepEqual(ITEMS, CORE_ITEMS);
});

test("CORE_POTIONS и POTIONS содержат >= 20 зелий всех трёх типов, включая potion-healing (2d4+2)", () => {
  assert.ok(CORE_POTIONS.length >= 20, `Expected >= 20 potions, got ${CORE_POTIONS.length}`);
  assert.deepEqual(POTIONS, CORE_POTIONS);

  const kinds = new Set(CORE_POTIONS.map((p) => p.kind));
  assert.ok(kinds.has("healing"), "Missing healing potions");
  assert.ok(kinds.has("buff"), "Missing buff potions");
  assert.ok(kinds.has("utility"), "Missing utility potions");

  const healing = CORE_POTIONS.find((p) => p.id === "potion-healing");
  assert.ok(healing, "Missing potion-healing");
  assert.equal(healing.kind, "healing");
  assert.equal(healing.formula, "2d4+2");
  assert.equal(healing.name, "Зелье лечения");
});

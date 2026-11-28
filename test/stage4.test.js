import test from "node:test";
import assert from "node:assert/strict";
import { CORE_FEATS, findCoreFeat } from "../src/feats-core.js";
import { FEATS, findFeat } from "../src/feats.js";
import { CORE_BACKGROUNDS, findCoreBackground } from "../src/backgrounds-core.js";
import { CONDITIONS, findCondition } from "../src/conditions.js";
import { MONSTERS, findMonster, searchMonsters } from "../src/monsters.js";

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

test("CORE_FEATS и FEATS содержат >= 112 записей (105 черт + 7 классовых умений) без запрещённых ключей", () => {
  assert.ok(Array.isArray(CORE_FEATS));
  assert.ok(CORE_FEATS.length >= 112, `Expected >= 112 feats, got ${CORE_FEATS.length}`);
  assert.deepEqual(FEATS, CORE_FEATS);

  const featsOnly = CORE_FEATS.filter(
    (f) => f.category === "Черта" || f.category === "Расовое"
  );
  const classTraits = CORE_FEATS.filter((f) => f.category === "Классовое");
  assert.equal(featsOnly.length, 105, `Expected 105 feats, got ${featsOnly.length}`);
  assert.equal(classTraits.length, 7, `Expected 7 class traits, got ${classTraits.length}`);

  assertNoForbiddenKeys(CORE_FEATS, "CORE_FEATS");

  for (const f of CORE_FEATS) {
    assert.ok(f.id && f.name && f.nameEn, `Missing id/name/nameEn on feat ${f.id}`);
    assert.ok(f.summary && f.description, `Missing summary/description on feat ${f.id}`);
  }

  assert.equal(findCoreFeat("Агент Порядка")?.id, "agent-of-order");
  assert.equal(findCoreFeat("Agent of Order")?.id, "agent-of-order");
  assert.equal(findFeat("agent-of-order")?.name, "Агент Порядка");
  assert.equal(findCoreFeat("Action Surge")?.id, "action-surge");
  assert.equal(findCoreFeat(""), undefined);
  assert.equal(findFeat(null), undefined);
});

test("CORE_BACKGROUNDS содержит все предыстории (>= 15) без запрещённых ключей", () => {
  assert.ok(Array.isArray(CORE_BACKGROUNDS));
  assert.ok(
    CORE_BACKGROUNDS.length >= 15,
    `Expected >= 15 backgrounds, got ${CORE_BACKGROUNDS.length}`
  );
  assertNoForbiddenKeys(CORE_BACKGROUNDS, "CORE_BACKGROUNDS");

  for (const b of CORE_BACKGROUNDS) {
    assert.ok(b.id && b.name && b.nameEn, `Missing id/name/nameEn on background ${b.id}`);
    assert.ok(b.description && b.feature?.name && b.feature?.description);
  }

  const acolyte = findCoreBackground("Аколит");
  assert.equal(acolyte?.id, "acolyte");
  assert.equal(findCoreBackground("Acolyte")?.id, "acolyte");
  assert.equal(findCoreBackground("acolyte")?.name, "Аколит");
  assert.equal(findCoreBackground(""), undefined);
});

test("CONDITIONS содержит 15 состояний PHB/SRD на русском и английском без запрещённых ключей", () => {
  assert.equal(CONDITIONS.length, 15);
  assertNoForbiddenKeys(CONDITIONS, "CONDITIONS");

  for (const c of CONDITIONS) {
    assert.ok(c.id && c.name && c.nameEn, `Missing id/name/nameEn on condition ${c.id}`);
    assert.ok(c.description && Array.isArray(c.rulesSummary) && c.rulesSummary.length > 0);
    assert.ok(Array.isArray(c.desc) && c.desc.length > 0, `Missing SRD desc on ${c.id}`);
    assert.equal(typeof c.index, "number");
  }

  assert.equal(findCondition("Ослеплён")?.id, "blinded");
  assert.equal(findCondition("Ослеплен")?.id, "blinded");
  assert.equal(findCondition("Blinded")?.id, "blinded");
  assert.equal(findCondition("blinded")?.name, "Ослеплён");
  assert.equal(findCondition("Истощение")?.id, "exhaustion");
  assert.equal(findCondition(""), undefined);
});

test("MONSTERS содержит >= 320 монстров SRD с рабочими findMonster и searchMonsters", () => {
  assert.ok(Array.isArray(MONSTERS));
  assert.ok(MONSTERS.length >= 320, `Expected >= 320 monsters, got ${MONSTERS.length}`);

  const goblin = findMonster("Goblin");
  assert.ok(goblin, "Missing Goblin");
  assert.equal(goblin.hpMax, 7);
  assert.equal(findMonster("Гоблин")?.id, goblin.id);

  const dragons = searchMonsters("", { type: "dragon" });
  assert.ok(dragons.length > 20, `Expected > 20 dragons, got ${dragons.length}`);
  assert.ok(searchMonsters("Red Dragon", { cr: "24" }).some((m) => m.nameEn === "Ancient Red Dragon"));
  assert.equal(findMonster(""), undefined);
});

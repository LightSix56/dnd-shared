import test from "node:test";
import assert from "node:assert/strict";
import { RACES, findRace } from "../src/races.js";

test("в библиотеке 84 официальные расы (30 MPMM + 54 Legacy) с уникальными id", () => {
  assert.equal(RACES.length, 84);
  assert.equal(new Set(RACES.map((r) => r.id)).size, 84);
  assert.equal(RACES.filter((r) => r.editionVariant === "mpmm").length, 30);
  assert.equal(RACES.filter((r) => r.editionVariant === "legacy").length, 54);
});

test("исключены homebrew, UA, Plane Shift и 2024 (включая встроенные UA-подрасы)", () => {
  const bannedTerms = ["авариэль", "гругач", "unearthed arcana", "plane shift", "ph24"];
  const bannedSources = new Set(["UA", "HB", "PSA", "PSIN", "PSZ", "PSK", "PSX", "PSD", "PSI", "PH24"]);
  for (const r of RACES) {
    assert.ok(!bannedSources.has(r.sourceBook), `${r.id} has banned sourceBook ${r.sourceBook}`);
    assert.ok(!/\bua\b/i.test(r.sourceBook) && !/^hb/i.test(r.sourceBook), `${r.id}: ${r.sourceBook}`);
    const blob = [r.name, r.nameEn, r.source, ...r.subraces.flatMap((s) => [s.name, s.nameEn, s.sourceBook ?? ""])]
      .join(" ")
      .toLowerCase();
    for (const term of bannedTerms) {
      assert.ok(!blob.includes(term), `${r.id} contains banned term "${term}"`);
    }
    assert.ok(!blob.includes("homebrew"), `${r.id} contains homebrew`);
  }
});

test("у каждой расы и подрасы валидные поля, скорости, тёмное зрение и непустые черты без HTML", () => {
  const validSizes = new Set(["Средний", "Маленький", "Средний или Маленький"]);
  for (const r of RACES) {
    assert.ok(r.id && r.name && r.nameEn && r.sourceBook && r.source, r.id);
    assert.ok(r.dndsuUrl.startsWith("https://dnd.su/"), r.id);
    assert.ok(validSizes.has(r.size), `${r.id} invalid size: ${r.size}`);
    assert.ok(r.speeds && typeof r.speeds.walk === "number" && r.speeds.walk >= 20, `${r.id} invalid walk speed`);
    assert.ok(typeof r.darkvision === "number" && [0, 60, 120].includes(r.darkvision), `${r.id} darkvision: ${r.darkvision}`);
    assert.ok(r.abilityBonuses && typeof r.abilityBonuses === "object", r.id);
    assert.ok(Array.isArray(r.languages), r.id);
    assert.ok(Array.isArray(r.aliases), r.id);
    assert.ok(Array.isArray(r.traits) && r.traits.length > 0, `${r.id} empty traits`);
    assert.ok(Array.isArray(r.subraces), r.id);
    assert.ok(Array.isArray(r.progression), r.id);

    for (const t of r.traits) {
      assert.ok(t.id && t.name && t.description, `${r.id} trait missing fields: ${JSON.stringify(t)}`);
      assert.equal(typeof t.combatRelevant, "boolean", `${r.id}.${t.id} combatRelevant`);
      assert.ok(!/<[a-z/][^>]*>/i.test(t.description), `${r.id}.${t.id} has leftover HTML`);
    }

    const subIds = new Set();
    for (const s of r.subraces) {
      assert.ok(s.id && s.name && s.nameEn, `${r.id} subrace missing fields`);
      assert.ok(!subIds.has(s.id), `${r.id} duplicate subrace id ${s.id}`);
      subIds.add(s.id);
      assert.ok(Array.isArray(s.traits) && s.traits.length > 0, `${r.id}.${s.id} empty traits`);
      for (const t of s.traits) {
        assert.ok(t.id && t.name && t.description, `${r.id}.${s.id} trait missing fields`);
        assert.equal(typeof t.combatRelevant, "boolean", `${r.id}.${s.id}.${t.id} combatRelevant`);
        assert.ok(!/<[a-z/][^>]*>/i.test(t.description), `${r.id}.${s.id}.${t.id} has leftover HTML`);
      }
    }

    for (const p of r.progression) {
      assert.ok(Number.isInteger(p.level) && p.level >= 1 && p.level <= 20, `${r.id} progression level ${p.level}`);
      assert.ok(p.traitId && p.name && p.description, `${r.id} progression missing fields`);
    }
  }
});

test("findRace находит расы и подрасы по русскому, английскому названию, id и алиасам", () => {
  assert.equal(findRace("Аасимар", "Защитник")?.race.id, "aasimar");
  assert.equal(findRace("aasimar-mpmm")?.race.id, "aasimar-mpmm");
  assert.equal(findRace("Эльф", "Высший эльф")?.subrace?.id, "high-elf");
  assert.equal(findRace("Elf", "High Elf")?.subrace?.id, "high-elf");
});

test("CORE_RACES совпадает по порядку с RACES и не содержит поле combat", async () => {
  const { CORE_RACES } = await import("../src/races-core.js");
  assert.deepEqual(CORE_RACES.map((r) => r.id), RACES.map((r) => r.id));
  for (const r of CORE_RACES) {
    assert.ok(r.traits.every((t) => !("combat" in t)), `${r.id} trait has combat`);
    assert.ok(r.subraces.every((s) => s.traits.every((t) => !("combat" in t))), `${r.id} subrace trait has combat`);
    assert.ok(r.progression.every((p) => !("combat" in p)), `${r.id} progression has combat`);
  }
});

test("регрессия: скорости подрас (halfling не перезаписывается 30) и swim/climb/fly скорости", () => {
  const halfling = findRace("halfling")?.race;
  assert.equal(halfling.speeds.walk, 25);
  for (const sr of halfling.subraces) {
    assert.equal(sr.speeds, undefined, `halfling.${sr.id} should not override walk speed`);
  }

  const woodElf = findRace("elf", "wood-elf")?.subrace;
  assert.equal(woodElf?.speeds?.walk, 35);

  const seaElf = findRace("elf", "sea-elf")?.subrace;
  assert.equal(seaElf?.speeds?.swim, 30);

  const tabaxi = findRace("tabaxi")?.race;
  assert.equal(tabaxi.speeds.climb, 20);
  const claws = tabaxi.traits.find((t) => t.id === "koshachi-kogti");
  assert.equal(claws?.combat?.naturalWeapon, "1d4");

  const tabaxiMpmm = findRace("tabaxi-mpmm")?.race;
  assert.equal(tabaxiMpmm.speeds.climb, 30);
  const clawsMpmm = tabaxiMpmm.traits.find((t) => t.id === "koshachi-kogti");
  assert.equal(clawsMpmm?.combat?.naturalWeapon, "1d6");

  assert.equal(findRace("giff")?.race.speeds.swim, 30);
  assert.equal(findRace("hadozee")?.race.speeds.climb, 30);
  assert.equal(findRace("sea-elf-mpmm")?.race.speeds.swim, 30);
  assert.equal(findRace("yuan-ti-mpmm")?.race.speeds.swim, 30);

  const winged = findRace("tiefling", "winged-tiefling")?.subrace;
  assert.equal(winged?.speeds?.fly, 30);
  assert.equal(winged?.speeds?.flyNoHeavyArmor, true);
  assert.equal(winged?.speeds?.flyNoHeavyOrMediumArmor, undefined);
});

test("регрессия: progression[].spell содержит корректное именительное название и круг из spells.json", () => {
  const tiefling = findRace("tiefling")?.race;
  const hellish = tiefling.progression.find((p) => !p.subraceId && p.level === 3);
  assert.equal(hellish?.spell?.name, "Адское возмездие");
  assert.equal(hellish?.spell?.level, 2);

  const zariel3 = tiefling.progression.find((p) => p.subraceId === "zariel" && p.level === 3);
  assert.equal(zariel3?.spell?.name, "Обжигающая кара");
  assert.equal(zariel3?.spell?.level, 2);

  const yuantiMpmm = findRace("yuan-ti-mpmm")?.race;
  const sugg = yuantiMpmm.progression.find((p) => p.level === 3);
  assert.equal(sugg?.spell?.name, "Внушение");
  assert.equal(sugg?.spell?.level, 2);

  const human = findRace("human")?.race;
  const locate = human.progression.find((p) => p.subraceId === "mark-of-finding" && p.level === 3);
  assert.equal(locate?.spell?.name, "Поиск предмета");
  assert.equal(locate?.spell?.level, 2);
});

test("у каждой из 84 рас есть валидный category", () => {
  const validCategories = new Set(["core", "multiverse", "setting", "spelljammer", "lineage"]);
  for (const r of RACES) {
    assert.ok(validCategories.has(r.category), `${r.id} invalid category: ${r.category}`);
  }
  assert.equal(findRace("human")?.race.category, "core");
  assert.equal(findRace("aasimar-mpmm")?.race.category, "multiverse");
  assert.equal(findRace("plasmoid")?.race.category, "spelljammer");
  assert.equal(findRace("custom-lineage")?.race.category, "lineage");
  assert.equal(findRace("warforged")?.race.category, "setting");
});

test("ключевые расы и подрасы содержат choices для мастера создания персонажа", () => {
  const koboldMpmm = findRace("kobold-mpmm")?.race;
  assert.equal(koboldMpmm?.choices?.isFlexibleASI, true);
  assert.deepEqual(koboldMpmm?.choices?.cantripChoice, {
    class: "sorcerer",
    abilityChoice: ["ИНТ", "МДР", "ХАР"],
  });

  const lizardfolkMpmm = findRace("lizardfolk-mpmm")?.race;
  assert.equal(lizardfolkMpmm?.choices?.extraSkillsCount, 2);

  const autognome = findRace("autognome")?.race;
  assert.deepEqual(autognome?.choices?.toolChoice, { category: "artisan", count: 2 });

  const astralElf = findRace("astral-elf")?.race;
  assert.ok(Array.isArray(astralElf?.choices?.cantripChoice?.spellOptions));
  assert.ok(astralElf.choices.cantripChoice.spellOptions.includes("Свет"));

  const simic = findRace("simic-hybrid")?.race;
  assert.ok(simic?.choices?.customFeatureChoice?.options?.length >= 3);

  const githyankiMpmm = findRace("githyanki-mpmm")?.race;
  assert.ok(githyankiMpmm?.choices?.cantripChoice);

  const harengonMpmm = findRace("harengon-mpmm")?.race;
  assert.deepEqual(harengonMpmm?.choices?.sizeChoice, ["Средний", "Маленький"]);

  const variantHuman = findRace("human", "variant-human")?.subrace;
  assert.equal(variantHuman?.choices?.hasFeat, true);
  assert.equal(variantHuman?.choices?.extraSkillsCount, 1);
});

test("findRace разрешает коллизии Legacy vs MPMM, префиксы и preferVariant", () => {
  const legacyAasimar = findRace("Аасимар", "Защитник");
  assert.equal(legacyAasimar?.race.id, "aasimar");
  assert.equal(legacyAasimar?.subrace?.id, "protector-aasimar");

  assert.equal(findRace("Аасимар")?.race.id, "aasimar");
  assert.equal(findRace("Аасимар (MPMM)")?.race.id, "aasimar-mpmm");
  assert.equal(findRace("Аасимар", undefined, { preferVariant: "mpmm" })?.race.id, "aasimar-mpmm");
  assert.equal(findRace("Дворф горный")?.race.id, "dwarf");
  assert.equal(findRace(null), undefined);
  assert.equal(findRace(""), undefined);
});

test("findCoreRace экспортируется из races-core.js и возвращает записи без combat", async () => {
  const { CORE_RACES, findCoreRace } = await import("../src/races-core.js");
  assert.equal(typeof findCoreRace, "function");
  const res = findCoreRace("Аасимар", "Защитник");
  assert.equal(res?.race.id, "aasimar");
  assert.equal(res?.subrace?.id, "protector-aasimar");
  assert.ok(res.race.traits.every((t) => !("combat" in t)));
  assert.ok(res.subrace.traits.every((t) => !("combat" in t)));
  assert.equal(findCoreRace("Аасимар (MPMM)")?.race.id, "aasimar-mpmm");
  assert.equal(findCoreRace("Дворф горный")?.race.id, "dwarf");
  assert.equal(CORE_RACES.length, 84);
});


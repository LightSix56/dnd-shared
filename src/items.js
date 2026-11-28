import weapons from "../data/weapons.json" with { type: "json" };
import itemsCore from "../data/items-core.json" with { type: "json" };
import potionsCore from "../data/potions-core.json" with { type: "json" };
import { createWeaponFinder, createItemFinder } from "./item-search.js";

export const WEAPONS = weapons;

export const SRD_WEAPONS = weapons
  .filter((w) => w.masterRecord)
  .slice()
  .sort((a, b) => a.masterRecord.order - b.masterRecord.order)
  .map((w) => {
    const { order: _order, ...record } = w.masterRecord;
    return record;
  });

export const ITEMS = itemsCore;
export const POTIONS = potionsCore;

/** Оружие по названию, алиасу, nameEn, id мастера или количественному префиксу */
export const findWeapon = createWeaponFinder(weapons);

/** Предмет (доспех, щит, снаряжение, инструмент, магия, зелье или оружие) по названию */
export const findItem = createItemFinder(itemsCore, findWeapon);

// Лёгкая версия для сайта листа: оружие, доспехи/снаряжение и зелья без боевых параметров мастера
import weapons from "../data/weapons-core.json" with { type: "json" };
import items from "../data/items-core.json" with { type: "json" };
import potions from "../data/potions-core.json" with { type: "json" };
import { createWeaponFinder, createItemFinder } from "./item-search.js";

export const CORE_WEAPONS = weapons;
export const CORE_ITEMS = items;
export const CORE_POTIONS = potions;

/** Оружие (без боевых параметров) по названию, алиасу, nameEn или количественному префиксу */
export const findCoreWeapon = createWeaponFinder(weapons);

/** Предмет (доспех, щит, снаряжение, инструмент, магия, зелье или оружие) по названию */
export const findCoreItem = createItemFinder(items, findCoreWeapon);

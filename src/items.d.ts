export type WeaponCategory =
  | "Простое рукопашное"
  | "Простое дальнобойное"
  | "Воинское рукопашное"
  | "Воинское дальнобойное";

export type WeaponDamageType = "колющий" | "рубящий" | "дробящий" | "особое";

export interface WeaponCombatDamageRoll {
  dice: string;
  mod: number;
  type: string;
}

export interface WeaponCombatParameters {
  kind: "melee" | "ranged";
  attackBonus: number;
  damage: WeaponCombatDamageRoll[];
  rangeNormal: number;
  rangeLong?: number;
  finesse: boolean;
  versatile: boolean;
  actionCost: string;
  category: "Simple" | "Martial";
  cost?: string;
  weight?: number;
  description: string;
}

export interface SRDWeapon {
  id: string;
  name: string;
  nameEn: string;
  kind: "melee" | "ranged";
  attackBonus: number;
  damage: WeaponCombatDamageRoll[];
  rangeNormal: number;
  rangeLong?: number;
  finesse: boolean;
  versatile: boolean;
  actionCost: string;
  category: "Simple" | "Martial";
  cost?: string;
  weight?: number;
  description: string;
}

export interface WeaponMasterRecord extends SRDWeapon {
  order: number;
}

export interface Weapon {
  name: string;
  nameEn?: string;
  aliases?: string[];
  category: WeaponCategory;
  damageDice: string;
  damageType: WeaponDamageType;
  properties: string[];
  rangeNormal?: number;
  rangeLong?: number;
  finesse?: boolean;
  versatileDice?: string;
  weight?: string;
  cost?: string;
  description?: string;
  specialGrip?: "lance";
  combat: WeaponCombatParameters;
  masterRecord: WeaponMasterRecord;
}

export type CompendiumItemCategory =
  | "Оружие"
  | "Доспех"
  | "Щит"
  | "Снаряжение"
  | "Зелье"
  | "Магический предмет"
  | "Инструмент";

export type ArmorCategory =
  | "Лёгкий доспех"
  | "Средний доспех"
  | "Тяжёлый доспех"
  | "Щит";

export interface CompendiumItem {
  name: string;
  nameEn?: string;
  category: CompendiumItemCategory;
  subcategory?: string;
  cost?: string;
  weight?: string;
  description: string;
  weapon?: {
    category: WeaponCategory;
    damageDice: string;
    damageType: WeaponDamageType;
    properties: string[];
    finesse?: boolean;
    versatileDice?: string;
    rangeNormal?: number;
    rangeLong?: number;
  };
  armor?: {
    category: ArmorCategory;
    baseAC: number;
    dexBonus: boolean;
    maxDexBonus?: number;
    strMinimum?: number;
    stealthDisadvantage?: boolean;
  };
}

export type PotionKind = "healing" | "buff" | "utility";

export interface PotionSpec {
  kind: PotionKind;
  id: string;
  name: string;
  nameEn: string;
  rarity: string;
  effectSummary: string;
  description: string;
  cost: string;
  weight: number;
  formula?: string;
  fixedHeal?: number;
  buffApplied?: string;
  tempHp?: number;
  utilityEffect?: string;
}

export const WEAPONS: Weapon[];
export const SRD_WEAPONS: SRDWeapon[];
export const ITEMS: CompendiumItem[];
export const POTIONS: PotionSpec[];

export function findWeapon(query: string | null | undefined): Weapon | undefined;
export function findItem(query: string | null | undefined): CompendiumItem | undefined;

import type {
  ArmorCategory,
  CompendiumItem,
  CompendiumItemCategory,
  PotionKind,
  PotionSpec,
  Weapon,
  WeaponCategory,
  WeaponDamageType,
} from "./items";

export type {
  ArmorCategory,
  CompendiumItem,
  CompendiumItemCategory,
  PotionKind,
  PotionSpec,
  WeaponCategory,
  WeaponDamageType,
};

export type CoreWeapon = Omit<Weapon, "combat" | "masterRecord">;

export const CORE_WEAPONS: CoreWeapon[];
export const CORE_ITEMS: CompendiumItem[];
export const CORE_POTIONS: PotionSpec[];

export function findCoreWeapon(query: string | null | undefined): CoreWeapon | undefined;
export function findCoreItem(query: string | null | undefined): CompendiumItem | undefined;

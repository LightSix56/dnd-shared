const normWeapon = (s) =>
  String(s ?? "")
    .toLowerCase()
    .replace(/ё/g, "е")
    .replace(/^(два|две|четыре|три|\d+)\s+/i, "")
    .trim();

const normItem = (s) =>
  String(s ?? "")
    .toLowerCase()
    .replace(/ё/g, "е")
    .trim();

export function weaponToCompendiumItem(w) {
  const props = Array.isArray(w.properties) ? w.properties : [];
  const desc =
    w.description ||
    `${w.name} (${w.category}). Урон: ${w.damageDice} ${w.damageType}.${props.length ? " Свойства: " + props.join(", ") : ""}`;
  const weapon = {
    category: w.category,
    damageDice: w.damageDice,
    damageType: w.damageType,
    properties: props,
    ...(w.finesse !== undefined ? { finesse: w.finesse } : {}),
    ...(w.versatileDice !== undefined ? { versatileDice: w.versatileDice } : {}),
    ...(w.rangeNormal !== undefined ? { rangeNormal: w.rangeNormal } : {}),
    ...(w.rangeLong !== undefined ? { rangeLong: w.rangeLong } : {}),
  };
  return {
    name: w.name,
    ...(w.nameEn !== undefined ? { nameEn: w.nameEn } : {}),
    category: "Оружие",
    subcategory: w.category,
    ...(w.cost !== undefined ? { cost: w.cost } : {}),
    ...(w.weight !== undefined ? { weight: w.weight } : {}),
    description: desc,
    weapon,
  };
}

/**
 * Создаёт функцию поиска оружия по названию, алиасам, nameEn, id или количественному префиксу.
 */
export function createWeaponFinder(weapons) {
  return function findWeapon(query) {
    const clean = normWeapon(query);
    if (!clean) return undefined;

    // 1. Direct exact match on name
    let found = weapons.find((w) => normWeapon(w.name) === clean);
    if (found) return found;

    // 1.1 Match nameEn, aliases, or masterRecord.id
    found = weapons.find(
      (w) =>
        (w.nameEn && normWeapon(w.nameEn) === clean) ||
        (Array.isArray(w.aliases) && w.aliases.some((a) => normWeapon(a) === clean)) ||
        (w.masterRecord?.id && normWeapon(w.masterRecord.id) === clean)
    );
    if (found) return found;

    // 2. Words subset match (e.g. "легкий арбалет" <-> "арбалет, легкий")
    const words = clean.split(/[\s,]+/).filter((w) => w.length > 2);
    if (words.length > 0) {
      found = weapons.find((w) => {
        const candidates = [
          normWeapon(w.name),
          ...(Array.isArray(w.aliases) ? w.aliases.map(normWeapon) : []),
          ...(w.nameEn ? [normWeapon(w.nameEn)] : []),
        ];
        return candidates.some((c) => words.every((word) => c.includes(word)));
      });
      if (found) return found;

      // 3. Stems match (e.g. "ручных топора" -> stems "ручн", "топор")
      const stems = words.map((w) => (w.length > 4 ? w.slice(0, 4) : w));
      found = weapons.find((w) => {
        const candidates = [
          normWeapon(w.name),
          ...(Array.isArray(w.aliases) ? w.aliases.map(normWeapon) : []),
        ];
        return candidates.some((c) => stems.every((stem) => c.includes(stem)));
      });
      if (found) return found;
    }

    // 4. Substring match
    return weapons.find((w) => {
      const candidates = [
        normWeapon(w.name),
        ...(Array.isArray(w.aliases) ? w.aliases.map(normWeapon) : []),
        ...(w.nameEn ? [normWeapon(w.nameEn)] : []),
      ];
      return candidates.some((c) => clean.includes(c) || c.includes(clean));
    });
  };
}

/**
 * Создаёт функцию поиска предмета компендиума с фоллбэком на поиск оружия.
 */
export function createItemFinder(items, findWeapon) {
  return function findItem(query) {
    const q = normItem(query);
    if (!q) return undefined;

    // 1. Direct exact match on name or nameEn
    let found = items.find(
      (it) => normItem(it.name) === q || (it.nameEn && normItem(it.nameEn) === q)
    );
    if (found) return found;

    // 2. Weapon lookup with aliases and normalized variations
    if (findWeapon) {
      const matchedWeapon = findWeapon(query);
      if (matchedWeapon) {
        return weaponToCompendiumItem(matchedWeapon);
      }
    }

    // 3. Words subset match
    const words = q.split(/[\s,]+/).filter((w) => w.length > 2);
    if (words.length > 0) {
      found = items.find((it) => {
        const itNorm = normItem(it.name);
        const itEnNorm = it.nameEn ? normItem(it.nameEn) : "";
        return (
          words.every((word) => itNorm.includes(word)) ||
          (itEnNorm && words.every((word) => itEnNorm.includes(word)))
        );
      });
      if (found) return found;
    }

    // 4. Substring match
    return items.find((it) => {
      const itNorm = normItem(it.name);
      return q.includes(itNorm) || itNorm.includes(q);
    });
  };
}

export function normText(value) {
  return String(value ?? "")
    .trim()
    .toLowerCase()
    .replace(/ё/g, "е");
}

export function findExactByKeys(list, query, keys) {
  const q = normText(query);
  if (!q) return undefined;
  return list.find((item) =>
    keys.some((k) => {
      const val = item?.[k];
      return typeof val === "string" && normText(val) === q;
    })
  );
}

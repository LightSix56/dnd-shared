import classes from "../data/classes.json" with { type: "json" };
import classOptions from "../data/class-options.json" with { type: "json" };
import { createClassFinder } from "./class-search.js";

/** Текущий активный потолок уровня классов/подклассов (11–20 ур. сохранены с hidden: true) */
export const MAX_ACTIVE_CLASS_LEVEL = 10;

const filterActiveClass = (cls) => ({
  ...cls,
  subclasses: cls.subclasses.map((sc) => ({
    ...sc,
    features: sc.features.filter((f) => !f.hidden),
  })),
});

const filterActiveOptions = (opts) =>
  Object.fromEntries(
    Object.entries(opts).map(([k, list]) => [
      k,
      Array.isArray(list) ? list.filter((item) => !item.hidden) : list,
    ])
  );

/** Полный список классов и подклассов, включая скрытые умения 11–20 уровней */
export const ALL_CLASSES = classes;

/** Активные классы и подклассы (только умения 1–10 уровней) */
export const CLASSES = classes.map(filterActiveClass);

/** Плоский список всех подклассов в формате, совместимом с class-defs.ts (умения 1–10 уровней) */
export const SUBCLASSES = CLASSES.flatMap((cls) =>
  cls.subclasses.map((sc) => ({
    classId: cls.id,
    className: cls.name,
    id: sc.id,
    name: sc.name,
    nameEn: sc.nameEn,
    source: sc.source ?? "",
    features: sc.features,
  }))
);

/** Классовые опции (стили боя, метамагия, инфузии, приёмы, руны, выстрелы, пси-силы, стихийные практики) до 10 ур. */
export const CLASS_OPTIONS = filterActiveOptions(classOptions);
export const ALL_CLASS_OPTIONS = classOptions;

const finder = createClassFinder(CLASSES);

/** Класс по русскому/английскому названию или id */
export const findClass = finder.findClass;

/** Подкласс внутри класса по id или названию класса и подкласса */
export const findSubclass = finder.findSubclass;

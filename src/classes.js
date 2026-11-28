import classes from "../data/classes.json" with { type: "json" };
import { createClassFinder } from "./class-search.js";

export const CLASSES = classes;

/** Плоский список всех подклассов в формате, совместимом с class-defs.ts */
export const SUBCLASSES = classes.flatMap((cls) =>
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

const finder = createClassFinder(classes);

/** Класс по русскому/английскому названию или id */
export const findClass = finder.findClass;

/** Подкласс внутри класса по id или названию класса и подкласса */
export const findSubclass = finder.findSubclass;

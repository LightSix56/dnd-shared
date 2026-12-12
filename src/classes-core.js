// Лёгкая версия для сайта листа: классы без боевых параметров, прогрессия, заклинания подклассов, опции классов и выборы колдуна
import classes from "../data/classes-core.json" with { type: "json" };
import progression from "../data/class-progression.json" with { type: "json" };
import classSpells from "../data/class-spells.json" with { type: "json" };
import classOptions from "../data/class-options.json" with { type: "json" };
import warlockChoices from "../data/warlock-choices.json" with { type: "json" };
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

const filterActiveProgression = (prog) =>
  Object.fromEntries(
    Object.entries(prog).map(([clsName, p]) => [
      clsName,
      {
        ...p,
        asiLevels: (p.asiLevels ?? []).filter((lv) => lv <= MAX_ACTIVE_CLASS_LEVEL),
        subclassFeatureLevels: (p.subclassFeatureLevels ?? []).filter(
          (lv) => lv <= MAX_ACTIVE_CLASS_LEVEL
        ),
        featuresByLevel: Object.fromEntries(
          Object.entries(p.featuresByLevel ?? {})
            .filter(([lv]) => Number(lv) <= MAX_ACTIVE_CLASS_LEVEL)
            .map(([lv, list]) => [lv, list.filter((f) => !f.hidden)])
            .filter(([, list]) => list.length > 0)
        ),
      },
    ])
  );

const filterActiveOptions = (opts) =>
  Object.fromEntries(
    Object.entries(opts).map(([k, list]) => [
      k,
      Array.isArray(list) ? list.filter((item) => !item.hidden) : list,
    ])
  );

export const ALL_CORE_CLASSES = classes;
export const CORE_CLASSES = classes.map(filterActiveClass);

export const ALL_CLASS_PROGRESSION = progression;
export const CLASS_PROGRESSION = filterActiveProgression(progression);

export const SUBCLASS_EXPANDED_SPELLS = classSpells.expandedSpells;
export const SUBCLASS_FULL_CLASS_SPELLS = classSpells.fullClassSpells;

export const ALL_CLASS_OPTIONS = classOptions;
export const CLASS_OPTIONS = filterActiveOptions(classOptions);

export const ALL_WARLOCK_INVOCATIONS = warlockChoices.invocations;
export const WARLOCK_INVOCATIONS = warlockChoices.invocations.filter((i) => !i.hidden);
export const WARLOCK_PACT_BOONS = warlockChoices.pactBoons;
export const GENIE_KINDS = warlockChoices.genieKinds;

/** Таинственный арканум (6–9 круги) скрыт до включения уровней 11–20; полная карта в ALL_WARLOCK_MYSTIC_ARCANUM_SPELLS */
export const ALL_WARLOCK_MYSTIC_ARCANUM_SPELLS = warlockChoices.mysticArcanumSpells;
export const WARLOCK_MYSTIC_ARCANUM_SPELLS = {};

const finder = createClassFinder(CORE_CLASSES);

/** Класс (без боевых параметров) по русскому/английскому названию или id */
export const findCoreClass = finder.findClass;

/** Подкласс (без боевых параметров) по id или названию класса и подкласса */
export const findCoreSubclass = finder.findSubclass;

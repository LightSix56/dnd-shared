// Лёгкая версия для сайта листа: классы без боевых параметров, прогрессия, заклинания подклассов и выборы колдуна
import classes from "../data/classes-core.json" with { type: "json" };
import progression from "../data/class-progression.json" with { type: "json" };
import classSpells from "../data/class-spells.json" with { type: "json" };
import warlockChoices from "../data/warlock-choices.json" with { type: "json" };
import { createClassFinder } from "./class-search.js";

export const CORE_CLASSES = classes;
export const CLASS_PROGRESSION = progression;
export const SUBCLASS_EXPANDED_SPELLS = classSpells.expandedSpells;
export const SUBCLASS_FULL_CLASS_SPELLS = classSpells.fullClassSpells;
export const WARLOCK_INVOCATIONS = warlockChoices.invocations;
export const WARLOCK_PACT_BOONS = warlockChoices.pactBoons;
export const GENIE_KINDS = warlockChoices.genieKinds;
export const WARLOCK_MYSTIC_ARCANUM_SPELLS = warlockChoices.mysticArcanumSpells;

const finder = createClassFinder(classes);

/** Класс (без боевых параметров) по русскому/английскому названию или id */
export const findCoreClass = finder.findClass;

/** Подкласс (без боевых параметров) по id или названию класса и подкласса */
export const findCoreSubclass = finder.findSubclass;

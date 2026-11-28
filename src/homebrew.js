// Домашний контент (homebrew): расы, классы, прогрессия и приёмы варвара (без боевых параметров)
import homebrewRaces from "../data/homebrew-races.json" with { type: "json" };
import homebrewClasses from "../data/homebrew-classes.json" with { type: "json" };
import homebrewTraits from "../data/homebrew-traits.json" with { type: "json" };

export const HOMEBREW_RACES = homebrewRaces;
export const HOMEBREW_CLASSES = homebrewClasses.classes;
export const HOMEBREW_CLASS_PROGRESSION = homebrewClasses.progression;
export const BARBARIAN_EXPLOITS = homebrewClasses.barbarianExploits;
export const ALTERNATE_BARBARIAN_TRAITS = homebrewTraits;

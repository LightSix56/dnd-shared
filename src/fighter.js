import { loadJson } from "./load-json.js";

const data = loadJson("../data/fighter.json");

/** Подклассы Воина (редакция 2014, dnd.su): умения и варианты на выбор */
export const FIGHTER_DATA = data;

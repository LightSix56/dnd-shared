import type { CoreFeat, FeatCategory } from "./feats-core";

export type { CoreFeat, FeatCategory };

export type Feat = CoreFeat;

export const FEATS: Feat[];

export function findFeat(query: string | null | undefined): Feat | undefined;

export interface ConditionInfo {
  id: string;
  index: number;
  name: string;
  nameEn: string;
  description: string;
  rulesSummary: string[];
  desc: string[];
  url: string;
}

export const CONDITIONS: ConditionInfo[];

export function findCondition(
  query: string | null | undefined
): ConditionInfo | undefined;

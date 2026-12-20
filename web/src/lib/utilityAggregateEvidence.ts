/** Named aggregate evidence metadata; no numerical rule evaluation. */
import {
  profileLanguages,
  profileReportHref,
  type ProfileCell,
  type ProfileLanguage,
} from "./aggregateProfileEvidence";

export const utilityProfileId = "oba-utility-si-pg17.12-v1";
export const utilityOutputId = "oba-utility-si-aggregate-v1";
const authorityId = "oba-utility-si-independent-hand-20261218";
const ruleIds = ["openfdd.util-interval", "openfdd.util-monthly"] as const;
export interface UtilityEvidence {
  ruleId: (typeof ruleIds)[number];
  languages: Record<ProfileLanguage, ProfileCell>;
}

function object(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : null;
}

function cell(value: unknown, language: ProfileLanguage): ProfileCell | null {
  const row = object(value);
  if (
    !row ||
    typeof row.status !== "string" ||
    !["verified", "failing", "stale", "unverified", "not implemented"].includes(
      row.status,
    ) ||
    typeof row.reason !== "string" ||
    row.casesRequired !== 7 ||
    typeof row.casesPassed !== "number" ||
    !Number.isSafeInteger(row.casesPassed) ||
    row.casesPassed < 0 ||
    row.casesPassed > 7 ||
    !Array.isArray(row.reports) ||
    !row.reports.every(
      (name) => typeof name === "string" && profileReportHref(name) !== null,
    ) ||
    (language !== "sql" && row.status !== "not implemented") ||
    (row.status === "verified" &&
      (row.casesPassed !== 7 || row.reports.length === 0)) ||
    (row.status === "not implemented" && row.casesPassed !== 0)
  )
    return null;
  return row as unknown as ProfileCell;
}

export function utilityAggregateEvidence(
  rules: readonly unknown[],
): UtilityEvidence[] | null {
  const result: UtilityEvidence[] = [];
  for (const ruleId of ruleIds) {
    const matches = rules.map(object).filter((rule) => rule?.id === ruleId);
    if (matches.length !== 1) return null;
    const profile = object(object(matches[0]?.profiles)?.[utilityProfileId]);
    if (
      profile?.authorityId !== authorityId ||
      profile?.outputContractId !== utilityOutputId ||
      profile?.conformanceLevel !== 1 ||
      profile?.coverageName !== "whole-typed-aggregate"
    )
      return null;
    const raw = object(profile.languages);
    const languages: Partial<Record<ProfileLanguage, ProfileCell>> = {};
    for (const language of profileLanguages) {
      const value = cell(raw?.[language], language);
      if (!value) return null;
      languages[language] = value;
    }
    result.push({
      ruleId,
      languages: languages as Record<ProfileLanguage, ProfileCell>,
    });
  }
  return result;
}

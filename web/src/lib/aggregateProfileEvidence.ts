/** Display metadata only; complete conformance checks belong to the report producer. */
export const oaProfileId = "openfdd-minimum-oa-postgres-16b34032-v1";
export const oaOutputId = "oba-openfdd-minimum-oa-aggregate-v1";
export const oaAuthorityId = "oba-openfdd-oa1-hand-source-20261216-v1";
export const profileLanguages = [
  "python",
  "rust",
  "sql",
  "r",
  "axon",
  "cdl",
] as const;
export type ProfileLanguage = (typeof profileLanguages)[number];
export interface ProfileCell {
  status: "verified" | "failing" | "stale" | "unverified" | "not implemented";
  casesPassed: number;
  casesRequired: number;
  reason: string;
  reports: string[];
}
export interface AggregateEvidence {
  authorityId: string;
  outputContractId: typeof oaOutputId;
  conformanceLevel: 1;
  languages: Record<ProfileLanguage, ProfileCell>;
}
function object(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : null;
}
function cell(value: unknown): ProfileCell | null {
  const row = object(value);
  if (
    !row ||
    typeof row.status !== "string" ||
    !["verified", "failing", "stale", "unverified", "not implemented"].includes(
      row.status,
    ) ||
    typeof row.reason !== "string" ||
    typeof row.casesPassed !== "number" ||
    !Number.isSafeInteger(row.casesPassed) ||
    row.casesPassed < 0 ||
    typeof row.casesRequired !== "number" ||
    !Number.isSafeInteger(row.casesRequired) ||
    row.casesRequired < row.casesPassed ||
    !Array.isArray(row.reports) ||
    !row.reports.every((item) => typeof item === "string")
  )
    return null;
  // A v1 verified badge requires the complete declared 101-member evidence set.
  if (
    row.status === "verified" &&
    (row.casesRequired !== 101 || row.casesPassed !== 101)
  )
    return null;
  return row as unknown as ProfileCell;
}
export function aggregateEvidence(
  rules: readonly unknown[],
): AggregateEvidence | null {
  const rule = rules.map(object).find((row) => row?.id === "openfdd.oa-1");
  const profile = object(object(rule?.profiles)?.[oaProfileId]);
  if (
    !profile ||
    profile.conformanceLevel !== 1 ||
    profile.outputContractId !== oaOutputId ||
    profile.authorityId !== oaAuthorityId
  )
    return null;
  const raw = object(profile.languages);
  const languages: Partial<Record<ProfileLanguage, ProfileCell>> = {};
  for (const language of profileLanguages) {
    const value = cell(raw?.[language]);
    if (
      !value ||
      (!["python", "rust"].includes(language) &&
        value.status !== "not implemented")
    )
      return null;
    languages[language] = value;
  }
  return {
    authorityId: profile.authorityId,
    outputContractId: oaOutputId,
    conformanceLevel: 1,
    languages: languages as Record<ProfileLanguage, ProfileCell>,
  };
}
export function profileReportHref(name: string): string | null {
  return /^[a-zA-Z0-9][a-zA-Z0-9._-]*\.json$/.test(name)
    ? `./conformance/profile-results/${name}`
    : null;
}

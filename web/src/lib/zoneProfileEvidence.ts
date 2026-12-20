/** Read-only presentation of the owned Zone profile; validation belongs to report admission. */
import { profileReportHref } from "./aggregateProfileEvidence";

export const zoneProfileId = "oba-zone-comfort-si-pandas-v1";
export const zoneAuthorityId = "oba-zone-comfort-independent-hand-20261218-v1";
export const zoneOutputId = "oba-zone-comfort-complete19-typed-v1";
const zoneReportFilename = "zone-comfort-python.json";
const members = [
  ["openfdd.zone-co2-hi", 9],
  ["openfdd.zone-rh", 8],
  ["openfdd.zone-temp-sp", 10],
] as const;
export interface ZoneProfileRow {
  ruleId: string;
  status: "verified" | "failing" | "stale" | "unverified" | "not implemented";
  casesPassed: number;
  casesRequired: number;
  reason: string;
  reports: string[];
}
function object(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : null;
}
export function zoneProfileEvidence(
  rules: readonly unknown[],
): ZoneProfileRow[] | null {
  const rows: ZoneProfileRow[] = [];
  for (const [ruleId, required] of members) {
    const matching = rules.map(object).filter((row) => row?.id === ruleId);
    if (matching.length !== 1) return null;
    const rule = matching[0];
    const profile = object(object(rule?.profiles)?.[zoneProfileId]);
    const languages = object(profile?.languages);
    const cell = object(languages?.python);
    if (
      !profile ||
      profile.authorityId !== zoneAuthorityId ||
      profile.outputContractId !== zoneOutputId ||
      profile.conformanceLevel !== 2 ||
      profile.seriesSemantics !== "source-screening-booleans" ||
      !languages ||
      Object.keys(languages).length !== 1 ||
      !cell ||
      object(object(rule?.languages)?.python)?.status !== "not implemented" ||
      typeof cell.status !== "string" ||
      ![
        "verified",
        "failing",
        "stale",
        "unverified",
        "not implemented",
      ].includes(cell.status) ||
      typeof cell.casesPassed !== "number" ||
      !Number.isSafeInteger(cell.casesPassed) ||
      cell.casesPassed < 0 ||
      cell.casesRequired !== required ||
      cell.casesPassed > required ||
      typeof cell.reason !== "string" ||
      !Array.isArray(cell.reports) ||
      !cell.reports.every(
        (name) =>
          name === zoneReportFilename && profileReportHref(name) !== null,
      ) ||
      new Set(cell.reports).size !== cell.reports.length ||
      (cell.status === "verified" &&
        (cell.casesPassed !== required || cell.reports.length === 0))
    )
      return null;
    rows.push({
      ruleId,
      status: cell.status as ZoneProfileRow["status"],
      casesPassed: cell.casesPassed,
      casesRequired: required,
      reason: cell.reason,
      reports: [...cell.reports],
    });
  }
  return rows;
}

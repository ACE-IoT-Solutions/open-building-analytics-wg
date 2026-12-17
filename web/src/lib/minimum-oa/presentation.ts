/** Metadata/transport checks only. Rust owns all source calculations. */
import {
  AUTHORITY_ID,
  OUTPUT_ID,
  PROFILE_ID,
  RULE_ID,
  type Envelope,
} from "./protocol";
const PATH = "packages/rust/crates/oba-rules/src/minimum_oa/mod.rs";
const MANIFEST = "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json";
const QUALIFIED =
  "8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186";
function object(value: unknown): Record<string, unknown> | undefined {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : undefined;
}
export function available(rule: unknown): boolean {
  const card = object(rule),
    implementations = object(card?.implementations);
  const rust = object(implementations?.rust);
  const record = object(object(rust?.profiles)?.[PROFILE_ID]);
  const reference = object(record?.membershipManifest);
  return Boolean(
    card?.id === RULE_ID &&
    card.family === "openfdd" &&
    object(object(card.pipeline)?.minimumOutdoorAir)?.profileId ===
      PROFILE_ID &&
    ["python", "rust", "sql", "r", "axon", "cdl"].every((language) => {
      const global = object(implementations?.[language]);
      return global?.status === "not_implemented" && global.path === null;
    }) &&
    record?.schemaVersion === "oba-profile-capability-v2" &&
    record.profileId === PROFILE_ID &&
    record.outputContractId === OUTPUT_ID &&
    record.authorityId === AUTHORITY_ID &&
    record.conformanceLevel === 1 &&
    typeof record.status === "string" &&
    ["implemented", "verified"].includes(record.status) &&
    record.path === PATH &&
    Object.keys(record).sort().join() ===
      "authorityId,conformanceLevel,membershipManifest,outputContractId,path,profileId,schemaVersion,status" &&
    reference?.path === MANIFEST &&
    reference.sha256 === QUALIFIED &&
    Object.keys(reference).sort().join() === "path,sha256",
  );
}
export interface Example {
  id: string;
  kind: string;
  case: { url: string; sha256: string };
  request: { url: string; sha256: string };
  expected: { url: string; sha256: string };
}
export function examples(value: unknown): Example[] {
  const index = object(value),
    rows = index?.examples;
  const reference = object(index?.membershipManifest);
  if (
    index?.schemaVersion !== "oba-minimum-oa-browser-index-v1" ||
    index.profileId !== PROFILE_ID ||
    index.outputContractId !== OUTPUT_ID ||
    index.authorityId !== AUTHORITY_ID ||
    index.conformanceLevel !== 1 ||
    reference?.path !== MANIFEST ||
    reference.sha256 !== QUALIFIED ||
    !Array.isArray(rows) ||
    rows.length !== 101
  )
    throw new Error("Missing exact OA case inventory.");
  const seen = new Set<string>();
  for (const value of rows) {
    const row = object(value);
    if (
      !row ||
      typeof row.id !== "string" ||
      !/^oa1:[a-zA-Z0-9_-]+$/.test(row.id) ||
      seen.has(row.id) ||
      typeof row.kind !== "string" ||
      ![
        "healthy",
        "fault",
        "boundary",
        "missing",
        "gate_off",
        "gap",
        "irregular",
      ].includes(row.kind)
    )
      throw new Error("Invalid OA case identity.");
    seen.add(row.id);
    for (const kind of ["case", "request", "expected"]) {
      const ref = object(row[kind]);
      if (
        ref?.url !== `./minimum-oa/cases/${row.id.slice(4)}/${kind}.json` ||
        typeof ref.sha256 !== "string" ||
        !/^[a-f0-9]{64}$/.test(ref.sha256)
      )
        throw new Error("Invalid OA case resource.");
    }
  }
  return rows as Example[];
}
export async function pinnedBytes(ref: {
  url: string;
  sha256: string;
}): Promise<Uint8Array> {
  const response = await fetch(ref.url);
  if (!response.ok)
    throw new Error(`Cannot load original OA request (${response.status}).`);
  const buffer = await response.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  const hex = Array.from(new Uint8Array(digest), (byte) =>
    byte.toString(16).padStart(2, "0"),
  ).join("");
  if (hex !== ref.sha256)
    throw new Error("Original OA request checksum differs.");
  return new Uint8Array(buffer);
}
export function envelope(raw: string): Envelope {
  // Responses only: no parsed request or JS number ever enters native evaluation.
  const value = object(JSON.parse(raw));
  if (value?.profileId !== PROFILE_ID)
    throw new Error("Unknown native aggregate envelope.");
  if (object(value.error)) {
    const error = object(value.error)!;
    if (
      Object.keys(value).sort().join() !== "error,profileId,ruleId" ||
      Object.keys(error).sort().join() !== "code,message,path,sourceSqlState" ||
      value.ruleId !== RULE_ID ||
      !["code", "path", "message"].every(
        (key) => typeof error[key] === "string",
      ) ||
      !(
        error.sourceSqlState === null ||
        typeof error.sourceSqlState === "string"
      )
    )
      throw new Error("Invalid native aggregate refusal.");
  } else {
    const aggregate = object(value.aggregate);
    if (
      Object.keys(value).sort().join() !== "aggregate,equipmentId,profileId" ||
      typeof value.equipmentId !== "string" ||
      !(
        value.aggregate === null ||
        (aggregate &&
          Object.keys(aggregate).sort().join() ===
            "active_hours,covered_hours,equipment_id,fault_hours,fault_pct" &&
          aggregate.equipment_id === value.equipmentId &&
          ["fault_hours", "covered_hours", "active_hours", "fault_pct"].every(
            (key) =>
              aggregate[key] === null ||
              (typeof aggregate[key] === "string" &&
                /^-?[0-9]+(?:\.[0-9]+)?$/.test(aggregate[key])),
          ))
      )
    )
      throw new Error("Invalid native aggregate result.");
  }
  return value as unknown as Envelope;
}
export function wellFormed(value: string): boolean {
  for (let i = 0; i < value.length; i++) {
    const unit = value.charCodeAt(i);
    if (unit >= 0xd800 && unit <= 0xdbff) {
      const next = value.charCodeAt(++i);
      if (!(next >= 0xdc00 && next <= 0xdfff)) return false;
    } else if (unit >= 0xdc00 && unit <= 0xdfff) return false;
  }
  return true;
}

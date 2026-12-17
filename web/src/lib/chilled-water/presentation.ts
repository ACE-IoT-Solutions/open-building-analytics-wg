/** Metadata and exact output presentation only; native Rust owns every calculation. */
import { PROFILE_ID, RULE_ID } from "./protocol";
import type { Rule } from "../content";
export const OUTPUT_ID = "oba-openfdd-chw-low-dt-aggregate-v1";
export const AUTHORITY_ID = "oba-openfdd-chw-low-dt-hand-source-20261216";
export const MANIFEST =
  "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json";
export const QUALIFIED =
  "56d0625cc6448c98cac0935e96202590fa2ae25bc87a1521ce0e6e7ed9029440";
export const FIELDS = [
  "equipment_id",
  "fault_hours",
  "covered_hours",
  "active_hours",
  "fault_pct",
] as const;
function object(value: unknown): Record<string, unknown> | undefined {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : undefined;
}
const PIPELINE = {
  profileId: PROFILE_ID,
  outputContractId: OUTPUT_ID,
  transportId: "oba-openfdd-chw-low-dt-json-v1",
  sourceCommit: "16b34032255f76fc4ff527c094c1b63f6f7085bd",
  requestSchema: "chw-low-delta/v1/request.schema.json",
  responseSchema: "chw-low-delta/v1/response.schema.json",
  diagnosticSchema: "chw-low-delta/v1/diagnostic.schema.json",
  caseSchema: "chw-low-delta/v1/case.schema.json",
  roleBindings: "chw-low-delta/v1/role-bindings.json",
  conformanceLevel: 1,
};
export function available(rule: unknown): boolean {
  const card = object(rule),
    implementations = object(card?.implementations);
  const rust = object(implementations?.rust),
    record = object(object(rust?.profiles)?.[PROFILE_ID]);
  const reference = object(record?.membershipManifest);
  const pipeline = object(object(card?.pipeline)?.chilledWaterLowDelta);
  return Boolean(
    card?.id === RULE_ID &&
    card.family === "openfdd" &&
    card.specVersion === "0.6.0" &&
    pipeline &&
    Object.keys(pipeline).length === Object.keys(PIPELINE).length &&
    Object.entries(PIPELINE).every(([key, value]) => pipeline[key] === value) &&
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
    record.path === "packages/rust/crates/oba-rules/src/chilled_water/mod.rs" &&
    Object.keys(record).sort().join() ===
      "authorityId,conformanceLevel,membershipManifest,outputContractId,path,profileId,schemaVersion,status" &&
    reference?.path === MANIFEST &&
    reference.sha256 === QUALIFIED &&
    Object.keys(reference).sort().join() === "path,sha256",
  );
}
export interface Asset {
  url: string;
  sha256: string;
}
export interface Example {
  id: string;
  kind: string;
  request: Asset;
}
export function examples(rule: Rule, raw: unknown): Example[] {
  const manifest = object(raw),
    rows = manifest?.cases;
  if (
    manifest?.profileId !== PROFILE_ID ||
    manifest.outputContractId !== OUTPUT_ID ||
    manifest.authorityId !== AUTHORITY_ID ||
    manifest.conformanceLevel !== 1 ||
    manifest.availability !== "qualified" ||
    !Array.isArray(rows) ||
    rows.length !== 66
  )
    throw new Error("Missing exact CHW source membership.");
  const projected = rule.chilledWaterPresentation;
  if (projected?.profileId !== PROFILE_ID || projected.examples.length !== 66)
    throw new Error("Missing literal CHW source assets.");
  const seen = new Set<string>();
  const result: Example[] = [];
  for (const raw of rows) {
    const row = object(raw);
    if (
      !row ||
      row.ruleId !== RULE_ID ||
      typeof row.caseId !== "string" ||
      !/^[a-zA-Z0-9_-]+$/.test(row.caseId) ||
      seen.has(row.caseId) ||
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
      throw new Error("Invalid CHW case identity.");
    seen.add(row.caseId);
    const matches = projected.examples.filter(
      (value) => value.id === row.caseId,
    );
    if (
      matches.length !== 1 ||
      matches[0]!.kind !== row.kind ||
      matches[0]!.files.length !== 3
    )
      throw new Error("CHW projected case membership differs.");
    let request: Asset | undefined;
    for (const name of ["case", "request", "expected"]) {
      const reference = object(row[name]);
      const assets = matches[0]!.files.filter(
        (value) => value.name === name + ".json",
      );
      if (
        reference?.path !==
          `rules/openfdd/chw-1/native-vectors/${row.caseId}/${name}.json` ||
        typeof reference.sha256 !== "string" ||
        !/^[a-f0-9]{64}$/.test(reference.sha256) ||
        assets.length !== 1 ||
        assets[0]!.sha256 !== reference.sha256 ||
        assets[0]!.url !==
          `./vectors/${RULE_ID}/native/${row.caseId}/${name}.json`
      )
        throw new Error("CHW literal resource reference differs.");
      if (name === "request") request = assets[0]!;
    }
    result.push({ id: row.caseId, kind: row.kind, request: request! });
  }
  return result;
}
export async function pinnedBytes(reference: Asset): Promise<Uint8Array> {
  const response = await fetch(reference.url);
  if (!response.ok)
    throw new Error(`Cannot load CHW source asset (${response.status}).`);
  const bytes = await response.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  const actual = Array.from(new Uint8Array(digest), (byte) =>
    byte.toString(16).padStart(2, "0"),
  ).join("");
  if (actual !== reference.sha256)
    throw new Error("CHW literal asset checksum differs.");
  return new Uint8Array(bytes);
}
export function wellFormed(value: string): boolean {
  for (let i = 0; i < value.length; i++) {
    const code = value.charCodeAt(i);
    if (code >= 0xd800 && code <= 0xdbff) {
      const next = value.charCodeAt(++i);
      if (!(next >= 0xdc00 && next <= 0xdfff)) return false;
    } else if (code >= 0xdc00 && code <= 0xdfff) return false;
  }
  return true;
}
export function identity(value: string | null): string {
  return value === null ? "NULL" : JSON.stringify(value);
}
export function download(name: string, value: string | Uint8Array) {
  if (typeof value === "string" && !wellFormed(value))
    throw new Error("Unpaired UTF-16 text has no exact UTF-8 download.");
  const part = typeof value === "string" ? value : new Uint8Array(value).buffer;
  const url = URL.createObjectURL(
    new Blob([part], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}
export function status(
  busy: boolean,
  snapshot?: import("./protocol").Snapshot,
): string {
  if (busy) return "Working locally…";
  if (snapshot?.mode === "refusal")
    return `Native request refused${snapshot.error ? ": " + snapshot.error.code : ""}; no partial group result.`;
  return snapshot
    ? "Complete native result ready."
    : "No current native result.";
}

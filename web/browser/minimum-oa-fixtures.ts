/* eslint-disable @typescript-eslint/no-explicit-any -- Captured wire ledgers retain unprojected native and host protocol shapes. */
/** Original frozen inputs only; no candidate output creates an expectation. */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
export const source = resolve("..");
const read = (name: string) => readFileSync(resolve(source, name));
const digest = (b: Buffer) => createHash("sha256").update(b).digest("hex");
const manifestBytes = read(
  "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json",
);
assert.equal(
  digest(manifestBytes),
  "8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186",
);
const manifest = JSON.parse(manifestBytes.toString());
export const cases = manifest.cases.map((row: any) => {
  const request = read(row.request.path),
    expected = read(row.expected.path),
    authority = read(row.case.path);
  assert.equal(digest(request), row.request.sha256);
  assert.equal(digest(expected), row.expected.sha256);
  assert.equal(digest(authority), row.case.sha256);
  return {
    id: row.caseId,
    request: request.toString("utf8"),
    bytes: [...request],
    expected: JSON.parse(expected.toString()),
    requestPath: row.request.path,
    expectedPath: row.expected.path,
    casePath: row.case.path,
  };
});
export const publicCases = JSON.parse(
  read("spec/minimum-oa/v1/contract-controls/_generated/hand.json").toString(),
).cases.map((row: any) => {
  const base = "spec/minimum-oa/v1/contract-controls/_generated/";
  const request = read(base + row.id + ".request.txt"),
    expected = read(base + row.id + ".expected.json");
  assert.equal(digest(request), row.requestSha256);
  assert.equal(digest(expected), row.expectedSha256);
  return {
    id: "public:" + row.id,
    request: request.toString("utf8"),
    bytes: [...request],
    expected: JSON.parse(expected.toString()),
  };
});
export const profile = "openfdd-minimum-oa-postgres-16b34032-v1";
export const rule = "openfdd.oa-1";
export const healthy = cases.find(
  (row: any) => row.id === "oa1:source-healthy-fraction20",
)!;

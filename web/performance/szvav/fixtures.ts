/** Literal prepared hand data; input and expected hashes are validated before any timer. */
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import { resolve } from "node:path";
import type { Snapshot } from "../../src/lib/unitary-szvav/protocol";
export interface Item {
  sample: number;
  request: string;
  expected: string;
  presentation: string;
}
export interface PreparedRule {
  ruleId: string;
  recipe: string;
  ui: Item[];
  worker: Item[];
}
export interface Fixture {
  sample: number;
  ruleId: string;
  requestJson: string;
  expected: unknown;
  presentation: Omit<Snapshot, "token">;
}
if (!process.env.SZVAV_PROFILE_INPUTS)
  throw Error("SZVAV_PROFILE_INPUTS required");
export const root = resolve(process.env.SZVAV_PROFILE_INPUTS);
export const index = JSON.parse(readFileSync(root + "/index.json", "utf8")) as {
  rules: PreparedRule[];
  files: { path: string; sha256: string; rawSha256: string }[];
  measurements: number;
  warmups: number;
};
if (
  index.rules.length !== 14 ||
  index.measurements !== 630 ||
  index.warmups !== 0
)
  throw Error("Exact first630 hand inventory required");
const expectedIds = Array.from(
  { length: 14 },
  (_, i) => `g36.szvav.fc${String(i + 2).padStart(2, "0")}`,
);
if (
  JSON.stringify(index.rules.map((r) => r.ruleId)) !==
  JSON.stringify(expectedIds)
)
  throw Error("Exact canonical fourteen rules in order required");
for (const rule of index.rules)
  if (
    rule.ui.length !== 20 ||
    rule.worker.length !== 25 ||
    JSON.stringify([...rule.ui, ...rule.worker].map((r) => r.sample)) !==
      JSON.stringify(Array.from({ length: 45 }, (_, i) => i + 1))
  )
    throw Error("No subset or warmup omission");
export function fixture(rule: PreparedRule, item: Item): Fixture {
  const read = (name: string) => {
    const body = readFileSync(root + "/" + name),
      pin = index.files.find((p) => p.path === name);
    if (!pin || createHash("sha256").update(body).digest("hex") !== pin.sha256)
      throw Error("Changed literal:" + name);
    const raw = gunzipSync(body).toString("utf8");
    if (createHash("sha256").update(raw).digest("hex") !== pin.rawSha256)
      throw Error("Changed decompressed literal:" + name);
    return raw;
  };
  return {
    sample: item.sample,
    ruleId: rule.ruleId,
    requestJson: read(item.request),
    expected: JSON.parse(read(item.expected)),
    presentation: JSON.parse(read(item.presentation)),
  };
}

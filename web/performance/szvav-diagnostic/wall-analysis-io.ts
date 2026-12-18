/** Saved file custody and independent literal comparisons only; no evaluator. */
import assert from "node:assert/strict";
import {
  readFileSync,
  existsSync,
  writeFileSync,
  openSync,
  readSync,
  closeSync,
  lstatSync,
  realpathSync,
} from "node:fs";
import { basename, dirname, join, resolve, sep } from "node:path";
import { createHash } from "node:crypto";
import { gunzipSync } from "node:zlib";
import { COHORT_INDEX, expectedSuccessContracts } from "./plan";
import { analyzeWallCampaign, type SavedRule } from "./wall-analysis";
interface Item {
  sample: number;
  request: string;
  expected: string;
  presentation: string;
}
interface Pin {
  path: string;
  sha256: string;
  rawSha256: string;
}
interface Cohorts {
  rules: { ruleId: string; ui: Item[]; worker: Item[] }[];
  files: Pin[];
  measurements: number;
  warmups: number;
}
const hash = (body: string | Buffer) =>
  createHash("sha256").update(body).digest("hex");
const json = (path: string) => JSON.parse(readFileSync(path, "utf8"));
function physicalPath(path: string) {
  let ancestor = resolve(path);
  const missing: string[] = [];
  while (!existsSync(ancestor)) {
    missing.unshift(basename(ancestor));
    const parent = dirname(ancestor);
    assert.notEqual(parent, ancestor, "No existing path ancestor");
    ancestor = parent;
  }
  return join(realpathSync(ancestor), ...missing);
}
function filePin(path: string) {
  const info = lstatSync(path);
  assert.ok(
    info.isFile() && !info.isSymbolicLink(),
    "Regular saved artifact required",
  );
  const fd = openSync(path, "r"),
    digest = createHash("sha256"),
    buffer = Buffer.alloc(65536);
  try {
    for (;;) {
      const n = readSync(fd, buffer, 0, buffer.length, null);
      if (!n) break;
      digest.update(buffer.subarray(0, n));
    }
  } finally {
    closeSync(fd);
  }
  return { bytes: info.size, sha256: digest.digest("hex") };
}
function safe(root: string, name: string) {
  const candidate = resolve(root, name);
  assert.ok(
    candidate.startsWith(resolve(root) + sep),
    "Saved path escapes declared root",
  );
  return candidate;
}
export function retainedRawSamples(freezeRoot: string) {
  return Array.from({ length: 14 }, (_, i) => {
    const ruleId = `g36.szvav.fc${String(i + 2).padStart(2, "0")}`;
    try {
      return {
        ruleId,
        jsonl: readFileSync(
          join(freezeRoot, "first-campaign", ruleId, "samples.jsonl"),
          "utf8",
        ),
      };
    } catch (error) {
      return { ruleId, error: String(error) };
    }
  });
}
export function readSavedWallCampaign(
  freezeRoot: string,
  cohortRoot: string,
  expectedWasmSha: string,
) {
  assert.match(expectedWasmSha, /^[a-f0-9]{64}$/);
  const beforeBytes = readFileSync(join(freezeRoot, "before.json"));
  const before = JSON.parse(beforeBytes.toString()),
    after = json(join(freezeRoot, "after.json"));
  assert.equal(before.wasmSha256, expectedWasmSha);
  assert.equal(before.cohortIndexSha256, COHORT_INDEX);
  assert.deepEqual(
    after.changed,
    [],
    "Original source/artifact/cohort post-custody must have zero drift",
  );
  assert.equal(after.filesChecked, before.inventory.length);
  assert.deepEqual(after.HTTP, before.HTTP);
  const started = json(
    join(freezeRoot, "first-campaign", "CAMPAIGN_STARTED.json"),
  );
  assert.equal(started.beforeSha256, hash(beforeBytes));
  assert.ok(
    Array.isArray(started.command) &&
      String(started.command.at(-1)).endsWith(
        "/playwright.unitary-szvav-wall-diagnostic.config.ts",
      ),
    "Distinct wall630 command required",
  );
  assert.equal(started.warmups, 0);
  assert.equal(started.workerSamples, 25);
  assert.equal(started.uiSamples, 20);
  assert.equal(started.rules, 14);
  assert.equal(started.total, 630);
  assert.deepEqual(started.unchangedLimits, [5, 16.7]);
  assert.equal(
    json(join(freezeRoot, "first-exit.json")).exitCode,
    0,
    "Failed original campaign cannot gain attribution credit",
  );
  const cohortBytes = readFileSync(join(cohortRoot, "index.json"));
  assert.equal(hash(cohortBytes), COHORT_INDEX);
  const index = JSON.parse(cohortBytes.toString()) as Cohorts;
  assert.equal(index.measurements, 630);
  assert.equal(index.warmups, 0);
  assert.equal(index.rules.length, 14);
  const pins = new Map(index.files.map((p) => [p.path, p]));
  assert.equal(pins.size, index.files.length);
  const members = [];
  for (const pin of index.files) {
    const body = readFileSync(safe(cohortRoot, pin.path));
    assert.equal(
      hash(body),
      pin.sha256,
      "Frozen cohort member differs: " + pin.path,
    );
    members.push({ path: pin.path, bytes: body.length, sha256: pin.sha256 });
  }
  const literal = (path: string) => {
    const pin = pins.get(path);
    assert.ok(pin, "Missing original literal pin");
    const raw = gunzipSync(readFileSync(safe(cohortRoot, path)));
    assert.equal(hash(raw), pin.rawSha256);
    return raw.toString("utf8");
  };
  const artifacts: { path: string; bytes: number; sha256: string }[] = [];
  const input: SavedRule[] = index.rules.map((rule) => {
    assert.equal(rule.ui.length, 20);
    assert.equal(rule.worker.length, 25);
    const folder = join(freezeRoot, "first-campaign", rule.ruleId);
    const samples = readFileSync(join(folder, "samples.jsonl"), "utf8")
      .split("\n")
      .filter(Boolean)
      .map((line) => JSON.parse(line));
    const expected = [
      ...rule.ui.map((item) => ({ phase: "ui" as const, ...item })),
      ...rule.worker.map((item) => ({ phase: "worker" as const, ...item })),
    ].map((item) => {
      const pin = pins.get(item.request);
      assert.ok(pin);
      return {
        phase: item.phase,
        sample: item.sample,
        requestSha256: pin.rawSha256,
      };
    });
    for (const [phase, item] of [
      ["ui", rule.ui[19]],
      ["worker", rule.worker[24]],
    ] as const) {
      const original = literal(item.request),
        expectedBody = JSON.parse(literal(item.expected));
      const actualRequest = gunzipSync(
        readFileSync(join(folder, phase + "-original-request.json.gz")),
      ).toString("utf8");
      const actualBody = gunzipSync(
        readFileSync(join(folder, phase + "-complete-native.json.gz")),
      ).toString("utf8");
      assert.equal(
        actualRequest,
        original,
        "Exact original phase request export",
      );
      assert.deepEqual(
        JSON.parse(actualBody),
        expectedBody,
        "Complete independent phase native envelope",
      );
    }
    const validated = json(join(folder, "validated-identity-contract.json"));
    const result = json(join(folder, "first-result.json")),
      capture = json(join(folder, "capture.json"));
    for (const name of [
      "samples.jsonl",
      "first-result.json",
      "capture.json",
      "validated-identity-contract.json",
      "ui-original-request.json.gz",
      "ui-complete-native.json.gz",
      "worker-original-request.json.gz",
      "worker-complete-native.json.gz",
      "main.cpuprofile",
      "trace.json",
      ...capture.targets.map(
        (t: { targetId: string }) => t.targetId + ".cpuprofile",
      ),
    ])
      artifacts.push({
        path: rule.ruleId + "/" + name,
        ...filePin(safe(folder, name)),
      });
    // No missing-main reconstruction: use exactly the retained constructor/events capture.
    assert.ok(validated.main && validated.contracts);
    assert.deepEqual(
      validated.contracts,
      expectedSuccessContracts(validated.main.calls, validated.main.phases),
    );
    return {
      ruleId: rule.ruleId,
      samples,
      expected,
      exportsVerified: { ui: true, worker: true },
      main: validated.main,
      capture,
      result,
    };
  });
  return {
    input,
    custody: {
      beforeSha256: hash(beforeBytes),
      afterSha256: hash(readFileSync(join(freezeRoot, "after.json"))),
      cohortIndexSha256: COHORT_INDEX,
      members,
      artifacts,
      wasmSha256: expectedWasmSha,
      sourceArtifactScope:
        "Zero drift per retained original post receipt; live advancing source trees are not reread/restamped",
      outputScope:
        "Every sample's original bounded full-field presentation proof plus two complete phase exports per rule; no invented per-sample raw export",
    },
  };
}
export function writeSavedWallAnalysis(
  freezeRoot: string,
  cohortRoot: string,
  output: string,
  expectedWasmSha: string,
) {
  assert.ok(!existsSync(output), "New offline output only");
  const physicalOutput = physicalPath(output);
  for (const root of [freezeRoot, cohortRoot])
    assert.ok(
      physicalOutput !== physicalPath(root) &&
        !physicalOutput.startsWith(physicalPath(root) + sep),
      "Offline output must be outside immutable inputs",
    );
  let report;
  try {
    const { input, custody } = readSavedWallCampaign(
      freezeRoot,
      cohortRoot,
      expectedWasmSha,
    );
    report = { ...analyzeWallCampaign(input), custody };
  } catch (error) {
    report = {
      status: "HOLD",
      error: String(error),
      rawSamples: retainedRawSamples(freezeRoot),
      cpuAttributionAllowed: false,
      acceptanceClaim: false,
    };
  }
  writeFileSync(output, JSON.stringify(report, null, 2) + "\n", { flag: "wx" });
  return report.status;
}

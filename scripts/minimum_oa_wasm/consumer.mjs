/** Unexecuted first-campaign driver. Original101 envelopes are the only science oracle. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  lstatSync,
  writeFileSync,
} from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [sourceArg, packageArg, outputArg, variant] = process.argv.slice(2);
assert(sourceArg && packageArg && outputArg);
assert(["positive", "actual-nim", "negative-card"].includes(variant));
const source = resolve(sourceArg),
  pkg = resolve(packageArg),
  output = resolve(outputArg);
assert(!existsSync(output), "First-output directory must not exist.");
mkdirSync(output);
const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");
function inventory(root, prefix = "") {
  return Object.fromEntries(
    readdirSync(join(root, prefix))
      .sort()
      .flatMap((name) => {
        const relative = prefix ? `${prefix}/${name}` : name;
        const stat = lstatSync(join(root, relative));
        assert(
          !stat.isSymbolicLink(),
          "Package custody requires ordinary files.",
        );
        return stat.isDirectory()
          ? Object.entries(inventory(root, relative))
          : [
              [
                relative,
                {
                  sha256: hash(readFileSync(join(root, relative))),
                  bytes: stat.size,
                },
              ],
            ];
      }),
  );
}
const save = (name, value) =>
  writeFileSync(join(output, name), value, { flag: "wx" });
const encode = (value) => JSON.stringify(value, null, 2) + "\n";
const profile = "openfdd-minimum-oa-postgres-16b34032-v1",
  rule = "openfdd.oa-1";
const boundary = (code, message) => ({
  profileId: profile,
  ruleId: rule,
  error: { code, path: "", message, sourceSqlState: null },
});
const unavailable = boundary(
  "profile_unavailable",
  "OA-1 profile is unavailable.",
);
const selector = boundary(
  "rule_identity",
  "Expected exact OA-1 rule selector.",
);
const syntax = boundary("strict_json", "Request must be strict UTF-8 JSON.");
function exact(actual, expected) {
  assert.equal(typeof actual, typeof expected);
  if (actual === null || expected === null)
    return assert.equal(actual, expected);
  if (Array.isArray(expected)) {
    assert(Array.isArray(actual));
    assert.equal(actual.length, expected.length);
    expected.forEach((value, index) => exact(actual[index], value));
  } else if (typeof expected === "object") {
    assert(!Array.isArray(actual));
    assert.deepEqual(Object.keys(actual).sort(), Object.keys(expected).sort());
    for (const key of Object.keys(expected)) exact(actual[key], expected[key]);
  } else assert(Object.is(actual, expected));
}
const completed = [],
  guards = [];
try {
  const manifestBytes = readFileSync(
    join(source, "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json"),
  );
  assert.equal(
    hash(manifestBytes),
    "8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186",
  );
  const manifest = JSON.parse(manifestBytes);
  assert.equal(manifest.profileId, profile);
  assert.equal(manifest.conformanceLevel, 1);
  assert.equal(manifest.cases.length, 101);
  assert.equal(new Set(manifest.cases.map((row) => row.caseId)).size, 101);
  const cases = manifest.cases.map((row) => ({ ...row, scope: "science101" }));
  const controlsPath = "spec/minimum-oa/v1/contract-controls/_generated";
  const handBytes = readFileSync(join(source, controlsPath, "hand.json"));
  assert.equal(
    hash(handBytes),
    "8e951f9941878ef654d361b71da44c3d7f7d442d5470b41635863a4761ddfa7b",
  );
  const publicControls = JSON.parse(handBytes).cases;
  assert.equal(publicControls.length, 5);
  for (const row of publicControls)
    cases.push({
      ruleId: rule,
      caseId: `public:${row.id}`,
      scope: "publicNul5",
      request: {
        path: `${controlsPath}/${row.id}.request.txt`,
        sha256: row.requestSha256,
      },
      expected: {
        path: `${controlsPath}/${row.id}.expected.json`,
        sha256: row.expectedSha256,
      },
    });
  const wasmBytes = readFileSync(join(pkg, "oba_wasm_bg.wasm"));
  const packageBefore = inventory(pkg);
  save(
    "before.json",
    encode({
      source,
      pkg,
      variant,
      node: process.version,
      wasmSha256: hash(wasmBytes),
      jsSha256: hash(readFileSync(join(pkg, "oba_wasm.js"))),
      manifestSha256: hash(manifestBytes),
      packageBefore,
      scienceExpectedWriter: false,
    }),
  );
  const native = await import(pathToFileURL(join(pkg, "oba_wasm.js")).href);
  await native.default({ module_or_path: wasmBytes });
  const detached = new Uint8Array([123, 125]);
  structuredClone(detached.buffer, { transfer: [detached.buffer] });
  const revoked = Proxy.revocable({}, {});
  revoked.revoke();
  const resizable = new ArrayBuffer(4, { maxByteLength: 8 });
  assert.equal(
    typeof resizable.resize,
    "function",
    "RAB support is required; no skipped guard.",
  );
  const outOfBounds = new Uint8Array(resizable, 2, 2);
  resizable.resize(1);
  exact(
    JSON.parse(native.preflight_minimum_oa(rule)),
    variant === "positive" ? {} : unavailable,
  );
  for (const [i, row] of cases.entries()) {
    assert.equal(row.ruleId, rule);
    const request = readFileSync(join(source, row.request.path));
    const expected = readFileSync(join(source, row.expected.path));
    assert.equal(hash(request), row.request.sha256);
    assert.equal(hash(expected), row.expected.sha256);
    const stem = String(i).padStart(3, "0");
    save(`${stem}.request.bin`, request);
    save(`${stem}.expected.json`, expected);
    const wanted = variant === "positive" ? JSON.parse(expected) : unavailable;
    const text = new TextDecoder("utf-8", {
      fatal: true,
      ignoreBOM: true,
    }).decode(request);
    for (const [ingress, value] of [
      ["bytes", new Uint8Array(request)],
      ["text", text],
    ]) {
      const raw = native.run_minimum_oa(rule, value);
      save(`${stem}.${ingress}.actual.json`, raw);
      exact(JSON.parse(raw), wanted);
      completed.push({
        caseId: row.caseId,
        sourceScope: row.scope,
        ingress,
        actualSha256: hash(raw),
        scope:
          variant === "positive"
            ? "complete-original-envelope"
            : "physical-unavailable-envelope",
      });
    }
  }
  let hits = 0;
  const poison = new Proxy(
    {},
    {
      get() {
        hits++;
        throw new Error("payload getter reached");
      },
      getPrototypeOf() {
        hits++;
        throw new Error("payload prototype reached");
      },
    },
  );
  function guard(name, id, payload, wanted) {
    const raw = native.run_minimum_oa(id, payload);
    save(`guard-${name}.json`, raw);
    exact(JSON.parse(raw), wanted);
    assert.equal(hits, 0);
    guards.push(name);
  }
  const prior = variant === "positive" ? selector : unavailable;
  guard("selector-before-payload", "unknown-rule", poison, prior);
  guard("uncoerced-selector", poison, poison, prior);
  guard("revoked-selector", revoked.proxy, poison, prior);
  const first = cases[0];
  const firstRequest = readFileSync(join(source, first.request.path));
  const padded = new Uint8Array(firstRequest.length + 14);
  padded.set(firstRequest, 7);
  const view = padded.subarray(7, 7 + firstRequest.length);
  for (const key of [
    "length",
    "constructor",
    "byteOffset",
    "buffer",
    Symbol.iterator,
    Symbol.toStringTag,
  ])
    Object.defineProperty(view, key, {
      get() {
        hits++;
        throw new Error("typed-array hook reached");
      },
    });
  guard(
    "owned-byte-view-no-hooks",
    rule,
    view,
    variant === "positive"
      ? JSON.parse(readFileSync(join(source, first.expected.path)))
      : unavailable,
  );
  const malformed = variant === "positive" ? syntax : unavailable;
  for (const [name, value] of [
    ["object", poison],
    ["undefined", undefined],
    ["boolean", true],
    ["number", 0],
    ["lone-high", "\ud800"],
    ["lone-low", "\udfff"],
    ["escaped-lone", String.raw`{"ignored":"\ud800"}`],
    ["invalid-utf8", new Uint8Array([255, 123])],
    ["raw-nul", new Uint8Array([0])],
    ["detached-bytes", detached],
    ["oob-resizable-bytes", outOfBounds],
    ["revoked-payload", revoked.proxy],
  ])
    guard(name, rule, value, malformed);
  for (const name of ["run", "run_source"]) {
    let error;
    try {
      native[name](rule, poison, poison, poison, poison);
    } catch (value) {
      error = value;
    }
    assert(error !== undefined && String(error));
    if (variant !== "negative-card")
      assert(String(error).includes("not_implemented"));
    save(`guard-global-${name}.txt`, String(error));
    assert.equal(hits, 0);
    guards.push(`global-${name}-refusal`);
  }
  assert.deepEqual(inventory(pkg), packageBefore);
  save(
    "receipt.json",
    encode({
      status: "PASS",
      variant,
      completed,
      guards,
      getterHits: hits,
      scienceCases: variant === "positive" ? 101 : 0,
      publicNulCases: variant === "positive" ? 5 : 0,
      scope:
        "Direct actual WASM only; no worker/UI/packaging/performance claim.",
    }),
  );
  console.log(
    `${variant}: ${completed.length} complete envelopes; ${guards.length} guards`,
  );
} catch (error) {
  save(
    "first-failure.json",
    encode({ error: String(error), completed, guards }),
  );
  throw error;
}

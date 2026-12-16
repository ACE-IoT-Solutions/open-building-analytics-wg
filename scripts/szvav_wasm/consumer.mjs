/** Complete original-wire comparisons; owner views are only bounded projections. */
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const [browser, input, output, variant] = process.argv.slice(2);
const api = await import(pathToFileURL(browser + "/oba_wasm.js"));
api.initSync({ module: fs.readFileSync(browser + "/oba_wasm_bg.wasm") });
const cases = JSON.parse(fs.readFileSync(input, "utf8"));
const trace = [
  "timestampUtc",
  "state",
  "transitionCount",
  "rawReason",
  "operatorSuppression",
  "heldSeconds",
];
const truth = ["raw", "unsuppressedConfirmed", "confirmed"];
function row(full, i) {
  return Object.fromEntries([
    ...trace.map((k) => [k, full.trace[k][i]]),
    ...truth.map((k) => [k, full.result[k][i]]),
    ...Object.keys(full.trace.processedMeans)
      .sort()
      .map((k) => ["processedMeans." + k, full.trace.processedMeans[k][i]]),
  ]);
}
function views(owner, full) {
  const s = JSON.parse(owner.snapshot_json());
  assert.deepEqual(s.metadata, {
    transportId: full.transportId,
    policyId: full.policyId,
    ruleId: full.ruleId,
    equipmentId: full.equipmentId,
    "result.policyId": full.result.policyId,
  });
  assert.deepEqual(s.summary, full.result.summary);
  assert.equal(s.rowCount, full.trace.timestampUtc.length);
  assert.equal(s.segmentCount, full.trace.segments.length);
  assert.deepEqual(s.rowFields, [
    ...trace,
    ...truth,
    ...Object.keys(full.trace.processedMeans)
      .sort()
      .map((k) => "processedMeans." + k),
  ]);
  assert.deepEqual(
    s.segmentFields,
    [...new Set(full.trace.segments.flatMap((x) => Object.keys(x)))].sort(),
  );
  for (const section of ["rows", "segments"]) {
    const expected =
      section === "rows"
        ? full.trace.timestampUtc.map((_, i) => row(full, i))
        : full.trace.segments;
    const joined = [];
    for (let start = 0; start < expected.length; start += 200) {
      const page = JSON.parse(owner.window_json(section, start));
      assert.equal(page.start, start);
      assert.ok(page.rows.length <= 200);
      joined.push(...page.rows);
    }
    assert.deepEqual(joined, expected);
    assert.deepEqual(s[section], JSON.parse(owner.window_json(section, 0)));
    for (const start of [
      -0,
      1,
      199,
      expected.length,
      2 ** 32,
      Number.MAX_SAFE_INTEGER,
    ]) {
      const page = JSON.parse(owner.window_json(section, start));
      assert.ok(Object.is(page.start, start));
      assert.deepEqual(page.rows, expected.slice(start, start + 200));
    }
    for (const start of [
      -1,
      0.5,
      NaN,
      Infinity,
      Number.MAX_SAFE_INTEGER + 1,
      "0",
      null,
      {},
      true,
    ]) {
      assert.throws(
        () => owner.window_json(section, start),
        (e) => JSON.parse(e).path === "/start",
      );
    }
  }
  for (const section of ["bad", null, 1, {}])
    assert.throws(
      () => owner.window_json(section, 0),
      (e) => JSON.parse(e).path === "/section",
    );
}
let getters = 0;
const poison = new Proxy(
  {},
  {
    get() {
      getters++;
      throw Error("payload read");
    },
    ownKeys() {
      getters++;
      throw Error("payload keys");
    },
  },
);
function sourceRefusal(id, code) {
  return {
    transportId: "oba-unitary-szvav-json-v1",
    policyId: "oba-g36-fcu-sz-60s-v1",
    ruleId: code === "unknown_rule" ? null : id,
    error: {
      code,
      path:
        code === "request_shape"
          ? ""
          : code === "invalid_configuration"
            ? "/card"
            : "/ruleId",
      message:
        code === "request_shape"
          ? "Request must be strict JSON."
          : code === "invalid_configuration"
            ? "Native card binding is inconsistent."
            : code === "not_implemented"
              ? "Native SZVAV implementation is unavailable."
              : "Unknown SZVAV rule.",
    },
  };
}
const records = [];
for (const c of cases) {
  const raw = api.run_unitary_szvav(c.ruleId, c.request),
    full = JSON.parse(raw);
  if (variant === "positive") {
    assert.deepEqual(full, c.expected, c.id);
    assert.equal(raw, c.nativeRaw, c.id + " installed0381 raw bytes");
  }
  if (full.error) {
    assert.throws(
      () => api.evaluate_unitary_szvav_owned(c.ruleId, c.request),
      (e) => e === raw,
    );
  } else {
    const owner = api.evaluate_unitary_szvav_owned(c.ruleId, c.request);
    try {
      assert.equal(owner.export_json(), raw);
      views(owner, full);
      assert.equal(owner.export_json(), raw);
    } finally {
      owner.free();
    }
  }
  records.push({ id: c.id, raw });
}
const guards = [];
for (const id of [
  "missing",
  "g36.szvav.fc2",
  "g36.szvav.fc002",
  "g36.szvav.fc+2",
  ...[...Array(14)].map(
    (_, i) => `g36.szvav.fc${String(i + 2).padStart(2, "0")}`,
  ),
]) {
  const raw = api.run_unitary_szvav(id, poison),
    refusal = JSON.parse(raw);
  assert.throws(
    () => api.evaluate_unitary_szvav_owned(id, poison),
    (e) => e === raw,
  );
  assert.equal(
    refusal.error.code,
    id === "missing" || !/^g36\.szvav\.fc(0[2-9]|1[0-5])$/.test(id)
      ? "unknown_rule"
      : variant === "actual-nim"
        ? "not_implemented"
        : variant === "negative-card"
          ? "invalid_configuration"
          : "request_shape",
  );
  assert.deepEqual(refusal, sourceRefusal(id, refusal.error.code));
  guards.push({ id, error: refusal.error });
}
const witness = cases.find((c) => c.id === "fc02-healthy");
assert.ok(witness);
const kinds = [];
for (const value of [null, undefined, 1, true, [], {}, poison]) {
  const raw = api.run_unitary_szvav(witness.ruleId, value),
    refusal = JSON.parse(raw);
  assert.throws(
    () => api.evaluate_unitary_szvav_owned(witness.ruleId, value),
    (e) => e === raw,
  );
  const code =
    variant === "actual-nim"
      ? "not_implemented"
      : variant === "negative-card"
        ? "invalid_configuration"
        : "request_shape";
  assert.equal(refusal.error.code, code);
  if (variant === "positive") {
    assert.equal(refusal.error.path, "");
    assert.equal(refusal.error.message, "Request must be strict JSON.");
  }
  assert.deepEqual(refusal, sourceRefusal(witness.ruleId, code));
  kinds.push({ kind: typeof value, error: refusal.error });
}
for (let index = 2; index <= 15; index++) {
  const id = `g36.szvav.fc${String(index).padStart(2, "0")}`;
  assert.throws(() => api.ensure_native(id));
  assert.throws(() => api.run(id, poison, poison, poison));
  const card = api.describe(id);
  assert.equal(card.implementations.rust.status, "not_implemented");
  assert.equal(card.implementations.rust.path, null);
}
const bridge = [];
for (const fallback of [false, true]) {
  const builtin = String.prototype.isWellFormed;
  try {
    if (fallback) String.prototype.isWellFormed = undefined;
    for (const fragment of [
      String.fromCharCode(0xd800),
      String.fromCharCode(0xdc00),
      "\\ud800",
      "\\udfff",
      "é温度",
      "😀",
    ]) {
      const request = witness.request.replaceAll("hand-sz", fragment);
      assert.notEqual(request, witness.request);
      const raw = api.run_unitary_szvav(witness.ruleId, request),
        full = JSON.parse(raw);
      if (full.error)
        assert.throws(
          () => api.evaluate_unitary_szvav_owned(witness.ruleId, request),
          (e) => e === raw,
        );
      else {
        const owner = api.evaluate_unitary_szvav_owned(witness.ruleId, request);
        try {
          assert.equal(owner.export_json(), raw);
        } finally {
          owner.free();
        }
      }
      const invalid =
        (/[\ud800-\udfff]/.test(fragment) && fragment.length === 1) ||
        fragment.startsWith("\\u");
      const code =
        variant === "actual-nim"
          ? "not_implemented"
          : variant === "negative-card"
            ? "invalid_configuration"
            : invalid
              ? "request_shape"
              : undefined;
      assert.equal(full.error?.code, code);
      if (code) assert.deepEqual(full, sourceRefusal(witness.ruleId, code));
      bridge.push({ fallback, fragment, code: code ?? null });
    }
  } finally {
    String.prototype.isWellFormed = builtin;
  }
}
assert.equal(getters, 0);
fs.writeFileSync(
  output,
  JSON.stringify({
    variant,
    records,
    guards,
    kinds,
    bridge,
    payloadGetterCalls: getters,
  }) + "\n",
);

/** Additive owner custody, full-byte compatibility and bounded view contract. */
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const [root, output] = process.argv.slice(2);
const cases = JSON.parse(fs.readFileSync(root + "/inputs.json", "utf8"));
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
    ...Object.entries(full.trace.processedMeans).map(([k, v]) => [
      "processedMeans." + k,
      v[i],
    ]),
  ]);
}
function views(owner, full) {
  const snapshot = JSON.parse(owner.snapshot_json());
  assert.deepEqual(Object.keys(snapshot), [
    "metadata",
    "summary",
    "rowCount",
    "segmentCount",
    "rowFields",
    "segmentFields",
    "rows",
    "segments",
  ]);
  assert.equal(snapshot.rowCount, full.trace.timestampUtc.length);
  assert.equal(snapshot.segmentCount, full.trace.segments.length);
  assert.deepEqual(snapshot.summary, full.result.summary);
  assert.deepEqual(snapshot.metadata, {
    transportId: full.transportId,
    policyId: full.policyId,
    ruleId: full.ruleId,
    equipmentId: full.equipmentId,
    "result.policyId": full.result.policyId,
  });
  assert.deepEqual(snapshot.rowFields, [
    ...trace,
    ...truth,
    ...Object.keys(full.trace.processedMeans).map((k) => "processedMeans." + k),
  ]);
  assert.deepEqual(
    snapshot.segmentFields,
    Object.keys(full.trace.segments[0] ?? {}),
  );
  assert.deepEqual(Object.keys(snapshot.metadata), [
    "transportId",
    "policyId",
    "ruleId",
    "equipmentId",
    "result.policyId",
  ]);
  for (const section of ["rows", "segments"]) {
    const n = section === "rows" ? snapshot.rowCount : snapshot.segmentCount;
    const expected =
      section === "rows"
        ? Array.from({ length: n }, (_, i) => row(full, i))
        : full.trace.segments;
    const joined = [];
    for (let start = 0; start < n; start += 200) {
      const page = JSON.parse(owner.window_json(section, start));
      assert.deepEqual(Object.keys(page), ["start", "rows"]);
      assert.equal(page.start, start);
      assert.ok(page.rows.length <= 200);
      joined.push(...page.rows);
    }
    assert.deepEqual(joined, expected);
    for (const start of [
      -0,
      1,
      199,
      n - 1,
      n,
      n + 1,
      2 ** 32,
      Number.MAX_SAFE_INTEGER,
    ].filter((x) => x >= 0)) {
      const page = JSON.parse(owner.window_json(section, start));
      assert.ok(Object.is(page.start, start));
      assert.deepEqual(page.rows, expected.slice(start, start + 200));
      if (page.rows.length)
        assert.deepEqual(
          Object.keys(page.rows[0]),
          Object.keys(expected[start]),
        );
    }
    assert.deepEqual(
      snapshot[section],
      JSON.parse(owner.window_json(section, 0)),
    );
  }
}
const receipts = [];
for (const variant of ["positive", "actual-nim", "negative-card"]) {
  const api = await import(
    pathToFileURL(root + "/" + variant + "/browser/oba_wasm.js")
  );
  api.initSync({
    module: fs.readFileSync(root + "/" + variant + "/browser/oba_wasm_bg.wasm"),
  });
  let passed = 0,
    refused = 0,
    getters = 0;
  const poison = new Proxy(
    {},
    {
      get() {
        getters++;
        throw Error("getter");
      },
      ownKeys() {
        getters++;
        throw Error("keys");
      },
    },
  );
  for (const c of cases) {
    const old = api.run_unitary_fcu(c.ruleId, c.request);
    const full = JSON.parse(old);
    if (full.error) {
      assert.throws(
        () => api.evaluate_unitary_fcu_owned(c.ruleId, c.request),
        (error) => error === old,
      );
      refused++;
    } else {
      const owner = api.evaluate_unitary_fcu_owned(c.ruleId, c.request);
      try {
        assert.equal(owner.export_json(), old);
        views(owner, full);
        assert.equal(owner.export_json(), old);
        passed++;
      } finally {
        owner.free();
      }
    }
  }
  for (const id of [
    "missing.fcu",
    ...[1, 2, 3, 4, 5].map((i) => `g36.fcu.fc0${i}`),
  ]) {
    const old = api.run_unitary_fcu(id, poison);
    assert.throws(
      () => api.evaluate_unitary_fcu_owned(id, poison),
      (error) => error === old,
    );
  }
  const healthy = cases.find((c) => c.id.endsWith("fc02-healthy"));
  assert.ok(healthy);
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
        const raw = healthy.request.replace("own FCU", fragment),
          old = api.run_unitary_fcu(healthy.ruleId, raw);
        if (JSON.parse(old).error)
          assert.throws(
            () => api.evaluate_unitary_fcu_owned(healthy.ruleId, raw),
            (e) => e === old,
          );
        else {
          const owner = api.evaluate_unitary_fcu_owned(healthy.ruleId, raw);
          assert.equal(owner.export_json(), old);
          owner.free();
        }
      }
    } finally {
      String.prototype.isWellFormed = builtin;
    }
  }
  if (variant !== "actual-nim") {
    const a = api.evaluate_unitary_fcu_owned(healthy.ruleId, healthy.request);
    const b = api.evaluate_unitary_fcu_owned(healthy.ruleId, healthy.request);
    const original = b.export_json();
    for (const start of [
      -1,
      0.5,
      NaN,
      Infinity,
      -Infinity,
      Number.MAX_SAFE_INTEGER + 1,
      "0",
      true,
      false,
      null,
      undefined,
      0n,
      new Number(0),
      new String("0"),
      poison,
    ])
      assert.throws(
        () => a.window_json("rows", start),
        (e) => JSON.parse(e).path === "/start",
      );
    for (const section of [
      "bad",
      null,
      undefined,
      true,
      0,
      0n,
      new String("rows"),
      poison,
    ])
      assert.throws(
        () => a.window_json(section, poison),
        (e) => JSON.parse(e).path === "/section",
      );
    assert.equal(a.export_json(), original);
    a.free();
    assert.throws(() => a.snapshot_json());
    assert.equal(b.export_json(), original);
    b.free();
  }
  assert.equal(getters, 0);
  receipts.push({ variant, passed, refused, getters, unicodeModes: 2 });
}
fs.writeFileSync(output, JSON.stringify({ receipts }, null, 2) + "\n");

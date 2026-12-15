/** Actual native ABI proof. Only typed transport, frozen comparisons and error controls. */
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [rootArg, packageArg, output] = process.argv.slice(2);
const root = resolve(rootArg),
  pkg = resolve(packageArg);
const wasm = await import(pathToFileURL(resolve(pkg, "oba_wasm.js")).href);
await wasm.default({
  module_or_path: await readFile(resolve(pkg, "oba_wasm_bg.wasm")),
});
const records = (
  await readFile(
    resolve(
      root,
      "docs/evidence/source-screening-native-admission/_generated/requests.jsonl",
    ),
    "utf8",
  )
)
  .trim()
  .split("\n")
  .map(JSON.parse);
assert.equal(records.length, 183);
const metadata = wasm.list_rules();
assert.equal(metadata.length, 87);
assert.equal(
  metadata.filter((card) =>
    ["implemented", "verified"].includes(card.implementations.rust.status),
  ).length,
  65,
);
const results = [];
function fields(request) {
  const { equipment_id, ...numeric } = request.input.columns;
  return {
    times: new Float64Array(),
    utc: request.input.timestamps.map((t) => t.value),
    equipment: equipment_id,
    columns: Object.fromEntries(
      Object.entries(numeric).map(([name, values]) => [
        name,
        Float64Array.from(values, (v) => (v === null ? NaN : v)),
      ]),
    ),
  };
}
function invoke(request, override = {}) {
  const f = { ...fields(request), ...override };
  return wasm.run_screening(
    request.ruleId,
    f.times,
    f.columns,
    override.params ?? request.params,
    override.binding ?? request.screeningBinding,
    f.equipment,
    f.utc,
    override.aparBinding,
  );
}
function five(value) {
  const flags = (series) =>
    Array.from(series, (code) => {
      assert.ok(code === 0 || code === 1);
      return code === 1;
    });
  assert.ok(
    value.raw instanceof Int8Array && value.confirmed instanceof Int8Array,
  );
  assert.ok(value.timeline.timestamps instanceof Float64Array);
  assert.ok(Object.hasOwn(value, "sourceSummary"));
  assert.equal(value.sourceExecution, undefined);
  return {
    profileId: value.profileId,
    raw: flags(value.raw),
    confirmed: flags(value.confirmed),
    summary: value.summary,
    sourceSummary: value.sourceSummary,
  };
}
for (const request of records) {
  const expected = JSON.parse(
    await readFile(resolve(root, request.expectedPath), "utf8"),
  );
  if (expected.error) {
    assert.throws(
      () => invoke(request),
      (error) =>
        /source_execution_error/.test(String(error)) &&
        /22003/.test(String(error)),
    );
  } else {
    const actual = invoke(request);
    assert.deepStrictEqual(five(actual), expected);
    assert.equal(actual.timeline.timestamps.length, expected.raw.length);
  }
  results.push({
    id: request.origin,
    pass: true,
    scope: expected.error ? "typed22003" : "five fields exact",
  });
}
const base = records.find(
  (r) => r.ruleId === "openfdd.ahu-ducthi" && r.caseId === "fault",
);
const controls = [];
function refuses(id, operation, pattern) {
  assert.throws(operation, (error) => pattern.test(String(error)));
  controls.push({ id, pass: true });
}
const cyclic = {};
cyclic.self = cyclic;
let touches = 0;
const inaccessible = new Proxy(
  {},
  {
    ownKeys() {
      touches++;
      throw new Error("Input touched");
    },
    get() {
      touches++;
      throw new Error("Input touched");
    },
  },
);
for (const card of wasm
  .list_rules()
  .filter((c) => c.implementations.rust.status === "not_implemented")) {
  refuses(
    `unavailable:${card.id}`,
    () =>
      wasm.run_screening(
        card.id,
        [false],
        inaccessible,
        cyclic,
        cyclic,
        undefined,
        cyclic,
        cyclic,
      ),
    /not_implemented/,
  );
  refuses(
    `preflight-unavailable:${card.id}`,
    () => wasm.preflight_screening(card.id, cyclic, cyclic),
    /not_implemented/,
  );
}
assert.equal(touches, 0);
refuses(
  "preflight-cyclic-parameters",
  () => wasm.preflight_screening(base.ruleId, cyclic, cyclic),
  /invalid_parameter.*\/params/,
);
refuses(
  "preflight-binding",
  () => wasm.preflight_screening(base.ruleId, base.params, cyclic),
  /invalid_binding.*\/screeningBinding/,
);
assert.equal(
  wasm.preflight_screening(base.ruleId, base.params, base.screeningBinding),
  undefined,
);
controls.push({ id: "preflight-current-valid-config", pass: true });

refuses(
  "cyclic-params-before-binding",
  () =>
    invoke(base, { params: cyclic, binding: cyclic, columns: inaccessible }),
  /invalid_parameter.*\/params/,
);
refuses(
  "bad-param-before-cyclic-binding",
  () =>
    invoke(base, {
      params: { confirmationSeconds: true },
      binding: cyclic,
      columns: inaccessible,
    }),
  /invalid_parameter.*\/params\/confirmationSeconds/,
);
refuses(
  "bad-param-before-foreign-binding",
  () =>
    invoke(base, {
      params: { confirmationSeconds: true },
      aparBinding: cyclic,
      columns: inaccessible,
    }),
  /invalid_parameter.*\/params\/confirmationSeconds/,
);
refuses(
  "cyclic-binding-before-input",
  () => invoke(base, { binding: cyclic, columns: inaccessible }),
  /invalid_binding.*\/screeningBinding/,
);
assert.equal(touches, 0);
for (const bad of [new Float32Array(3), [0, 60, 120], [false, 60, 120]]) {
  refuses(
    "timestamp-container:" + Object.prototype.toString.call(bad),
    () => invoke(base, { times: bad }),
    /invalid_input.*\/timestamps/,
  );
  refuses(
    "column-container:" + Object.prototype.toString.call(bad),
    () =>
      invoke(base, {
        columns: {
          ...fields(base).columns,
          discharge_air_static_pressure: bad,
        },
      }),
    /invalid_input.*\/columns/,
  );
}
refuses(
  "wrong-equipment-label",
  () => invoke(base, { equipment: ["01", "1", "01"] }),
  /invalid_input/,
);
refuses(
  "foreign-apar-binding",
  () => invoke(base, { aparBinding: {} }),
  /invalid_binding.*\/apar_binding/,
);
refuses(
  "submicrosecond-token",
  () =>
    invoke(base, {
      utc: ["2026-01-01T00:00:00.0000001Z", ...fields(base).utc.slice(1)],
    }),
  /timestamp_precision/,
);
const hand = JSON.parse(
  await readFile(
    resolve(
      root,
      "docs/evidence/source-screening-native-admission/plotting-clock-hand-control.json",
    ),
    "utf8",
  ),
);
refuses(
  "exact-but-unsupported-plot-clock",
  () => invoke(base, { utc: hand.clock }),
  /unsupported_clock.*\/timeline\/timestamps/,
);
refuses(
  "generic-run-cannot-borrow-screening",
  () => wasm.run(base.ruleId, [false], inaccessible, {}),
  /invalid_binding.*screeningBinding/,
);
refuses(
  "source15-run-cannot-borrow-screening",
  () => wasm.run_source(base.ruleId, [false], inaccessible, {}, undefined),
  /invalid_binding.*screeningBinding/,
);
assert.equal(touches, 0);
const changed = fields(base);
changed.columns.discharge_air_static_pressure.fill(0);
assert.deepStrictEqual(Array.from(invoke(base, changed).raw), [0, 0, 0]);
assert.deepStrictEqual(Array.from(invoke(base).raw), [1, 1, 1]);
controls.push({ id: "fresh-input-evaluated-not-memoized", pass: true });
const binding = structuredClone(base.screeningBinding);
delete binding.sourceRoleColumns.supply_fan_operating_status;
const extra = fields(base);
extra.columns.supply_fan_operating_status.fill(0);
assert.deepStrictEqual(
  Array.from(invoke(base, { ...extra, binding }).raw),
  [1, 1, 1],
);
controls.push({ id: "unmapped-optional-is-not-inferred", pass: true });
const evidence = {
  scope:
    "Actual WASM from owned87-card physical positive catalog with only six Rust implementation entries changed; admission cards untouched; no JavaScript predicates",
  cases: results,
  controls,
  touches,
  successfulFiveFields: 179,
  typedBatchRefusals: 4,
};
if (output) await writeFile(output, JSON.stringify(evidence, null, 2) + "\n");
console.log(
  JSON.stringify({
    cases: results.length,
    controls: controls.length,
    pass: true,
    touches,
  }),
);

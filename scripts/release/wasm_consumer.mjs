// Exercise the actual extracted browser JS/WASM; retain lexical source fragments.
import fs from "node:fs";
import assert from "node:assert/strict";
const [directory, inputs, output] = process.argv.slice(2);
const source = fs.readFileSync(`${directory}/oba_wasm.js`);
const engine = await import(
  `data:text/javascript;base64,${source.toString("base64")}`
);
await engine.default({
  module_or_path: fs.readFileSync(`${directory}/oba_wasm_bg.wasm`),
});
const data = JSON.parse(fs.readFileSync(inputs, "utf8"));
assert.deepEqual(engine.list_rules(), data.cards);
for (const card of data.cards) assert.deepEqual(engine.describe(card.id), card);
const capture = (fn) => {
  try {
    return { ok: fn() };
  } catch (error) {
    return { error: JSON.parse(String(error)) };
  }
};
const results = data.requests.map(({ id, requestRaw, paramsRaw }) => {
  const direct = capture(() => engine.run_economizer(id, requestRaw));
  const retained = capture(() => {
    const batch = new engine.EconomizerBatch(id, requestRaw);
    try {
      return batch.run(id, paramsRaw);
    } finally {
      batch.free();
    }
  });
  assert.deepEqual(retained, direct, `${id}: exact raw output/error envelope`);
  return direct.error ? { error: direct.error } : JSON.parse(direct.ok);
});
let freshParameterComparisons = 0,
  typedPriorityComparisons = 0;
for (const id of new Set(data.requests.map((r) => r.id))) {
  const first = data.requests.find(
    (r) =>
      r.id === id &&
      !capture(() => engine.run_economizer(id, r.requestRaw)).error,
  );
  assert.ok(first, `${id}: success fixture required`);
  const request = JSON.parse(first.requestRaw);
  const batch = new engine.EconomizerBatch(id, first.requestRaw);
  for (const params of [
    {},
    { confirmationSeconds: 0 },
    { confirmationSeconds: 30 },
    { pollSeconds: 60 },
    false,
    { unknown: 0 },
    { confirmationSeconds: 0 },
  ]) {
    const text = JSON.stringify(params);
    assert.deepEqual(
      capture(() => batch.run(id, text)),
      capture(() =>
        engine.run_economizer(id, JSON.stringify({ ...request, params })),
      ),
    );
    freshParameterComparisons++;
  }
  const malformed = {
    ...request,
    frame: { timestamps: ["bad"], columns: {} },
    weather: { timestamps: ["bad"], columns: {} },
    params: false,
  };
  const bad = new engine.EconomizerBatch(id, JSON.stringify(malformed));
  for (const params of [false, { unknown: 1 }, {}, request.params ?? null]) {
    assert.deepEqual(
      capture(() => bad.run(id, JSON.stringify(params))),
      capture(() =>
        engine.run_economizer(id, JSON.stringify({ ...malformed, params })),
      ),
    );
    typedPriorityComparisons++;
  }
  const mismatch = {
    ...request,
    economizerBinding: { ...request.economizerBinding, equipmentId: "OTHER" },
  };
  const other = new engine.EconomizerBatch(id, JSON.stringify(mismatch));
  assert.deepEqual(
    capture(() => other.run(id, "{}")),
    capture(() =>
      engine.run_economizer(id, JSON.stringify({ ...mismatch, params: {} })),
    ),
  );
  typedPriorityComparisons++;
  let reads = 0;
  const proxy = new Proxy(
    {},
    {
      get() {
        reads++;
        throw Error("read before availability");
      },
    },
  );
  const unavailable = data.cards.find(
    (c) => c.implementations.rust.status === "not_implemented",
  ).id;
  for (const missing of ["unknown.rule", ...(unavailable ? [unavailable] : [])])
    for (const fn of [
      () => new engine.EconomizerBatch(missing, proxy),
      () => batch.run(missing, proxy),
    ]) {
      const actual = capture(fn);
      assert.equal(
        actual.error.code,
        missing === "unknown.rule" ? "unknown_rule" : "not_implemented",
      );
      typedPriorityComparisons++;
    }
  assert.equal(reads, 0);
  batch.free();
  bad.free();
  other.free();
}
const scheduleResults = (data.scheduleRequests || []).map(
  ({ id, requestRaw }) =>
    JSON.parse(engine.run_schedule_runtime(id, requestRaw)),
);
let schedulePreflightChecks = 0;
if (scheduleResults.length) {
  let reads = 0;
  const poison = new Proxy(
    {},
    {
      get() {
        reads++;
        throw Error("schedule payload read before availability");
      },
    },
  );
  const unavailable = data.cards.find(
    (card) => card.implementations.rust.status === "not_implemented",
  );
  for (const id of ["unknown.rule", ...(unavailable ? [unavailable.id] : [])]) {
    assert.deepEqual(
      JSON.parse(engine.run_schedule_runtime(id, poison)),
      JSON.parse(engine.preflight_schedule_runtime(id)),
    );
    schedulePreflightChecks++;
  }
  assert.equal(reads, 0);
}
fs.writeFileSync(
  output,
  JSON.stringify({
    results,
    freshParameterComparisons,
    typedPriorityComparisons,
    scheduleResults,
    schedulePreflightChecks,
  }),
);

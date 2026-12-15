import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const root = process.cwd();
const pkg = path.resolve(process.argv[2] || "web/pkg");
const native = await import(pathToFileURL(path.join(pkg, "oba_wasm.js")).href);
native.initSync({ module: fs.readFileSync(path.join(pkg, "oba_wasm_bg.wasm")) });
const definition = JSON.parse(fs.readFileSync(path.join(root, "rules/apar/r25/vectors/fault/case.json")));
const times = new Float64Array([0, 60, 120]);
const columns = {
  ahu_occupied_operation_status: new Float64Array([1, 1, 1]),
  apar_operating_mode: new Float64Array([1, 1, 1]),
  discharge_air_temperature: new Float64Array([23, 23, 23]),
  discharge_air_temperature_setpoint: new Float64Array([20, 20, 20]),
};
const labels = ["AHU-APAR", "AHU-APAR", "AHU-APAR"];
const batch = new native.AparBatch("apar.r25", times, columns, labels);
const checks = [];
try {
  assert.deepEqual(Array.from(batch.run("apar.r25", definition.params, definition.aparBinding).raw), [1, 1, 1]);
  assert.deepEqual(Array.from(batch.run("apar.r25", { ...definition.params, temperatureAllowance: 4 }, definition.aparBinding).raw), [0, 0, 0]);
  columns.discharge_air_temperature.fill(20);
  assert.deepEqual(Array.from(batch.run("apar.r25", definition.params, definition.aparBinding).raw), [1, 1, 1]);
  let touched = 0;
  const poisonous = new Proxy({}, { ownKeys() { touched++; throw new Error("input inspected"); }, get() { touched++; throw new Error("input inspected"); } });
  const cyclic = {}; cyclic.self = cyclic;
  const unavailable = native.list_rules().filter(card => card.implementations.rust.status === "not_implemented");
  assert.equal(unavailable.length, 22);
  for (const card of unavailable) {
    for (const api of ["constructor", "run"]) {
      assert.throws(() => {
        if (api === "constructor") new native.AparBatch(card.id, [false], poisonous, poisonous);
        else batch.run(card.id, cyclic, poisonous);
      }, error => String(error).includes(`not_implemented: no native Rust kernel for ${card.id}`));
      checks.push({ id: card.id, api, result: "early refusal" });
    }
  }
  assert.equal(touched, 0);
  for (const bad of [[0,60,120], [false,60,120], new Float32Array([0,60,120])]) {
    assert.throws(() => new native.AparBatch("apar.r25", bad, columns, labels), error => String(error).includes("Float64Array"));
  }
  const result = { scope: "Actual current compiled WASM immutable batch; no numerical expectation generation", freshParameterRuns: 2, copiedInputImmutable: true, knownUnavailable: 22, earlyRefusals: checks.length, proxyReads: touched, invalidTimestampContainersRejected: 3, checks };
  fs.writeFileSync(process.argv[3] || "/tmp/oba-apar-cache-batch-replay.json", JSON.stringify(result, null, 2) + "\n");
  console.log(JSON.stringify({ freshParameterRuns: 2, copiedInputImmutable: true, earlyRefusals: checks.length, proxyReads: touched, invalidTimestampContainersRejected: 3 }));
} finally { batch.free(); }

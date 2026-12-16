/** Compare original raw diagnostics to independently installed Python source witnesses. */
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const [browser, input, output] = process.argv.slice(2);
const api = await import(pathToFileURL(browser + "/oba_wasm.js"));
api.initSync({ module: fs.readFileSync(browser + "/oba_wasm_bg.wasm") });
const source = JSON.parse(fs.readFileSync(input, "utf8")),
  records = [];
for (const c of source.records) {
  const raw = api.run_unitary_szvav(c.ruleId, c.request),
    full = JSON.parse(raw);
  assert.deepEqual(full, c.expected, c.id);
  if (full.error)
    assert.throws(
      () => api.evaluate_unitary_szvav_owned(c.ruleId, c.request),
      (e) => e === raw,
    );
  else {
    const owner = api.evaluate_unitary_szvav_owned(c.ruleId, c.request);
    try {
      assert.equal(owner.export_json(), raw);
    } finally {
      owner.free();
    }
  }
  records.push({ ...c, nativeRaw: raw });
}
fs.writeFileSync(
  output,
  JSON.stringify({ scope: source.scope, records }, null, 2) + "\n",
);

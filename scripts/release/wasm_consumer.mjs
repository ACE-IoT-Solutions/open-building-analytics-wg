// Execute the exact browser distribution in Node with its actual WASM bytes.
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
const results = data.requests.map(({ id, request }) => {
  let actual;
  try {
    actual = JSON.parse(engine.run_economizer(id, JSON.stringify(request)));
  } catch (error) {
    actual = { error: JSON.parse(String(error)) };
  }
  return actual;
});
fs.writeFileSync(output, JSON.stringify(results));

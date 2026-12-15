// Controlled external build imports actual production modules and substitutes only availability.
// It does not advertise catalog or packaged capability. Requests remain raw strings.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const wasm = require(process.argv[2]);
const cases = fs.readFileSync(process.argv[3], 'utf8').trim().split('\n').map(JSON.parse);
assert.equal(cases.length, 270);
for (const test of cases) {
  let actual;
  try {
    actual = JSON.parse(wasm.run_reset_trim(test.id, test.line));
  } catch (refusal) {
    actual = JSON.parse(refusal);
  }
  assert.deepEqual(actual, test.expected, test.name);
}
console.log('Actual production module Node/WASM passed 70 + 174 + 20 + 6 controls');

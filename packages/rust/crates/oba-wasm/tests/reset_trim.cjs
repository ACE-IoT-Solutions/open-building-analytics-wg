// Run against wasm-bindgen --target nodejs output; no card capability is advertised.
const assert = require('node:assert/strict');
const wasm = require(process.argv[2]);
let inspected = false;
const hostile = new Proxy({}, { get() { inspected = true; throw Error('inspected'); } });
for (const id of ['openfdd.reset-1', 'openfdd.trim-1']) {
  for (const request of [hostile, null, 'invalid', '{}']) {
    assert.throws(() => wasm.run_reset_trim(id, request), value => {
      assert.deepEqual(JSON.parse(value), {error: {code: 'not_implemented', path: '/ruleId'}});
      return true;
    });
  }
  for (const name of ['run', 'run_source']) {
    assert.throws(() => wasm[name](id, new Float64Array([NaN]), hostile, hostile, hostile),
      value => String(value).startsWith('not_implemented'));
  }
}
assert.equal(inspected, false);
console.log('RESET/TRIM WASM availability and generic-transport ownership passed');

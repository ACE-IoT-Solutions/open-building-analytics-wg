const fs = require('node:fs');
const wasm = require('/tmp/oba-aircx-wasm-positive-release-20261215/oba_wasm.js');
for (const line of fs.readFileSync(0, 'utf8').trimEnd().split('\n')) {
  const { id, requestJSON } = JSON.parse(line);
  // Only the outer envelope is parsed in JS; all admitted operand JSON remains exact text.
  process.stdout.write(wasm.run_aircx(id, requestJSON) + '\n');
}

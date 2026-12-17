/** Actual compiled unavailable-target preflight; no fault equations or expected arrays. */
import assert from "node:assert/strict";
import { readFile, readdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [packagePath, output] = process.argv.slice(2);
const pkg = resolve(packagePath);
const wasm = await import(pathToFileURL(resolve(pkg, "oba_wasm.js")).href);
await wasm.default({
  module_or_path: await readFile(resolve(pkg, "oba_wasm_bg.wasm")),
});
const cards = wasm.list_rules();
const rulesRoot = new URL("../../rules/", import.meta.url);
const authoredCards = await Promise.all(
  (await readdir(rulesRoot, { recursive: true }))
    .filter((path) => path.endsWith("/card.yaml"))
    .map(async (path) =>
      JSON.parse(await readFile(new URL(path, rulesRoot), "utf8")),
    ),
);
const byId = (a, b) => a.id.localeCompare(b.id);
assert.deepEqual([...cards].sort(byId), authoredCards.sort(byId));
const ids = cards
  .filter((card) => card.implementations.rust.status === "not_implemented")
  .map((card) => card.id);
assert.ok(
  ids.length > 0,
  "Expected unavailable catalog definitions to exercise.",
);
let touches = 0;
const poison = new Proxy(
  {},
  {
    get() {
      touches++;
      throw Error("decoded unavailable input");
    },
    ownKeys() {
      touches++;
      throw Error("enumerated unavailable input");
    },
  },
);
const results = [];
for (const id of ids) {
  for (const entrypoint of ["preflight_screening", "run_screening"]) {
    let failure;
    try {
      if (entrypoint === "preflight_screening")
        wasm.preflight_screening(id, poison, poison);
      else
        wasm.run_screening(
          id,
          new Float64Array([NaN]),
          poison,
          poison,
          poison,
          poison,
          poison,
          poison,
        );
    } catch (e) {
      failure = String(e);
    }
    assert.match(failure ?? "accepted", /not_implemented/);
    results.push({ id, entrypoint, failure });
  }
}
// Three VPACC channels now use dedicated native batches.
// Generic calls still refuse before touching caller columns and parameters.
const vpaccIds = [
  "vpacc.airflow",
  "vpacc.reheat-differential",
  "vpacc.zone-temperature",
];
for (const id of vpaccIds) {
  wasm.ensure_native(id);
  assert.throws(
    () => wasm.run(id, new Float64Array([NaN]), poison, poison),
    /batch_only/,
  );
  assert.deepEqual(JSON.parse(wasm.run_vpacc(id, poison)), {
    policyId: "oba-vpacc-6964-corrected-60s-v1",
    error: { code: "invalid_configuration", path: "" },
  });
}
assert.equal(touches, 0);
const receipt = {
  rules: ids.length,
  vpaccNativeBatchGuards: vpaccIds.length,
  controls: results.length,
  touches,
  pass: true,
  results,
};
if (output) await writeFile(output, JSON.stringify(receipt, null, 2) + "\n");
console.log(
  JSON.stringify({
    rules: ids.length,
    controls: results.length,
    touches,
    pass: true,
  }),
);

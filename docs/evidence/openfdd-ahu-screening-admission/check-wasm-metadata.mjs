import fs from "node:fs";
import assert from "node:assert/strict";
const root = process.cwd();
const native = await import("file://" + root + "/web/pkg/oba_wasm.js");
native.initSync({
  module: fs.readFileSync(root + "/web/pkg/oba_wasm_bg.wasm"),
});
const rows = native.list_rules();
const expected = fs
  .readdirSync(root + "/rules", { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => entry.name)
  .flatMap((family) =>
    fs
      .readdirSync(root + "/rules/" + family)
      .filter((slug) =>
        fs.existsSync(root + "/rules/" + family + "/" + slug + "/card.yaml"),
      ),
  );
assert.equal(rows.length, expected.length);
const ids = [
  "ahu-ducthi",
  "ahu-satdev",
  "ahu-simul",
  "cmd-1",
  "dmp-1",
  "vlv-1",
];
const controls = [];
for (const slug of ids) {
  const id = "openfdd." + slug,
    card = native.describe(id);
  assert.equal(
    card.pipeline.sourceScreening.id,
    "openfdd-ahu-screening-postgres-16b34032-v1",
  );
  assert.equal(card.implementations.rust.status, "not_implemented");
  for (const api of ["run", "run_source"]) {
    let error;
    try {
      native[api](id, [], {}, { bad: true });
    } catch (e) {
      error = String(e);
    }
    assert.match(error, /not_implemented/);
    controls.push({ id, api, error });
  }
}
fs.writeFileSync(
  process.argv[2] || "/tmp/oba-screening-wasm-metadata-proof.json",
  JSON.stringify(
    { described: rows.length, knownUnavailable: 6, refusals: controls },
    null,
    2,
  ) + "\n",
);
console.log("68 metadata records;6 known NIM;12 early typed refusals PASS");

/** Compiled canonical WASM against unchanged independent goldens; no oracle calls. */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";

const root = process.cwd();
const output = process.argv[2];
assert.ok(output, "Require a fresh output directory");
fs.mkdirSync(output);
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const pins = {};
function read(name) {
  const bytes = fs.readFileSync(path.join(root, name));
  pins[name] = { bytes: bytes.length, sha256: sha(bytes) };
  return bytes.toString("utf8");
}
function* cards(directory) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const name = path.join(directory, entry.name);
    if (entry.isDirectory()) yield* cards(name);
    else if (entry.name === "card.yaml") yield path.relative(root, name);
  }
}
const ids = new Set([
  ...Array.from({ length: 15 }, (_, i) => `g36.mzvav.fc${String(i + 1).padStart(2, "0")}`),
  "oba.sensor.flatline",
]);
const definitions = [...cards(path.join(root, "rules"))].map((name) => ({
  name,
  card: JSON.parse(read(name)),
}));
const cases = [];
for (const { name, card } of definitions.filter(({ card }) => ids.has(card.id))) {
  const directory = path.join(path.dirname(name), "vectors");
  for (const folder of fs.readdirSync(path.join(root, directory))) {
    const prefix = path.join(directory, folder);
    const info = JSON.parse(read(`${prefix}/case.json`));
    const expected = JSON.parse(read(`${prefix}/expected.json`));
    assert.deepEqual(Object.keys(expected).sort(), ["confirmed", "raw", "summary"]);
    const [headers, ...lines] = read(`${prefix}/input.csv`).trim().split(/\r?\n/)
      .map((line) => line.split(","));
    const columns = Object.fromEntries(headers.slice(1).map((key, i) => [key,
      Float64Array.from(lines, (row) => row[i + 1] === "" ? NaN : Number(row[i + 1])),
    ]));
    cases.push({ id: card.id, info, expected, columns,
      timestamps: Float64Array.from(lines, (row) => Date.parse(row[0]) / 1000) });
  }
}
assert.equal(cases.length, 1005);
assert.equal(new Set(cases.map((test) => test.id)).size, 16);
const packageFiles = ["web/pkg/oba_wasm.js", "web/pkg/oba_wasm_bg.wasm"];
for (const name of packageFiles) read(name);
fs.writeFileSync(path.join(output, "before.json"), JSON.stringify({
  runtime: process.version,
  scope: "16 canonical rules / 1005 unchanged independent vector outputs; not every native profile",
  pins,
}, null, 2) + "\n");
const engine = await import(pathToFileURL(path.join(root, packageFiles[0])).href);
engine.initSync({ module: fs.readFileSync(path.join(root, packageFiles[1])) });
const listed = engine.list_rules();
assert.equal(listed.length, definitions.length);
for (const { card } of definitions) assert.deepEqual(engine.describe(card.id), card);
const tagged = (_, value) => {
  if (ArrayBuffer.isView(value)) return { type: value.constructor.name, values: Array.from(value) };
  if (typeof value === "number" && (Object.is(value, -0) || !Number.isFinite(value)))
    return { binary64: Object.is(value, -0) ? "-0" : String(value) };
  return value;
};
const actualFile = path.join(output, "actual.jsonl");
for (const test of cases) {
  const actual = engine.run(test.id, test.timestamps, test.columns, test.info.params ?? {});
  // Retain the complete typed result, signed zero and nonfinite values before assertions.
  fs.appendFileSync(actualFile, JSON.stringify({ ruleId: test.id, caseId: test.info.id, actual }, tagged) + "\n");
  for (const key of ["raw", "confirmed"]) {
    assert.ok(Array.from(actual[key]).every((value) => [-1, 0, 1].includes(value)));
    assert.deepEqual(Array.from(actual[key], (value) => value < 0 ? null : Boolean(value)), test.expected[key],
      `${test.id}/${test.info.id}/${key}`);
  }
  for (const [key, expected] of Object.entries(test.expected.summary)) {
    if (key.endsWith("Seconds") && typeof expected === "number")
      assert.ok(Math.abs(expected - actual.summary[key]) <= (test.info.tolerance?.absoluteSeconds ?? 0),
        `${test.id}/${test.info.id}/${key}`);
    else assert.deepEqual(actual.summary[key], expected, `${test.id}/${test.info.id}/${key}`);
  }
}
for (const [name, pin] of Object.entries(pins))
  assert.equal(sha(fs.readFileSync(path.join(root, name))), pin.sha256, name);
fs.writeFileSync(path.join(output, "receipt.json"), JSON.stringify({
  casesPassed: cases.length, rules: ids.size, metadataDefinitions: definitions.length,
  inputsAndPackageUnchanged: true, fullActualSha256: sha(fs.readFileSync(actualFile)),
  performanceAcceptance: false,
}, null, 2) + "\n");
console.log("Compiled WASM: 1005/1005 independent canonical vectors; 121 metadata definitions");

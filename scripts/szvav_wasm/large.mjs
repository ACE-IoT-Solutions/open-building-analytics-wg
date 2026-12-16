/** Full fresh-WASM hand large replay; records every native row/control cut. No timings. */
import fs from "node:fs";
import zlib from "node:zlib";
import crypto from "node:crypto";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const [browser, installed, output] = process.argv.slice(2);
const api = await import(pathToFileURL(browser + "/oba_wasm.js"));
api.initSync({ module: fs.readFileSync(browser + "/oba_wasm_bg.wasm") });
fs.mkdirSync(output);
const source = JSON.parse(fs.readFileSync(installed + "/receipt.json", "utf8"));
assert.equal(source.records.length, 36);
const pins = JSON.parse(
  fs.readFileSync(installed + "/compressed-body-custody.json", "utf8"),
);
const hash = (bytes) => crypto.createHash("sha256").update(bytes).digest("hex");
for (const [name, digest] of Object.entries(pins))
  assert.equal(hash(fs.readFileSync(installed + "/" + name)), digest, name);
const read = (path) => zlib.gunzipSync(fs.readFileSync(path)).toString("utf8");
const records = [];
const fields = [
  "timestampUtc",
  "state",
  "transitionCount",
  "rawReason",
  "operatorSuppression",
  "heldSeconds",
];
const truth = ["raw", "unsuppressedConfirmed", "confirmed"];
for (const c of source.records) {
  const folder = installed + "/" + c.recipe + "-" + c.rows;
  const request = read(folder + "/request.json.gz"),
    expected = JSON.parse(read(folder + "/expected.json.gz"));
  const raw = api.run_unitary_szvav(c.ruleId, request);
  fs.writeFileSync(
    output + "/" + c.recipe + "-" + c.rows + ".json.gz",
    zlib.gzipSync(raw),
  );
  assert.deepEqual(JSON.parse(raw), expected);
  assert.equal(raw, read(folder + "/rust-cli.json.gz").replace(/\n$/, ""));
  const owner = api.evaluate_unitary_szvav_owned(c.ruleId, request);
  let counts = {};
  try {
    assert.equal(owner.export_json(), raw);
    const s = JSON.parse(owner.snapshot_json());
    assert.deepEqual(s.summary, expected.result.summary);
    assert.equal(s.rowCount, c.rows);
    assert.equal(s.segmentCount, expected.trace.segments.length);
    assert.deepEqual(s.rowFields, [
      ...fields,
      ...truth,
      ...Object.keys(expected.trace.processedMeans)
        .sort()
        .map((k) => "processedMeans." + k),
    ]);
    assert.deepEqual(
      s.segmentFields,
      [
        ...new Set(expected.trace.segments.flatMap((v) => Object.keys(v))),
      ].sort(),
    );
    for (const section of ["rows", "segments"]) {
      const n = section === "rows" ? s.rowCount : s.segmentCount;
      let readCount = 0;
      for (let start = 0; start < n; start += 200) {
        const page = JSON.parse(owner.window_json(section, start));
        assert.equal(page.start, start);
        assert.equal(page.rows.length, Math.min(200, n - start));
        const wanted =
          section === "segments"
            ? expected.trace.segments.slice(start, start + 200)
            : expected.trace.timestampUtc
                .slice(start, start + 200)
                .map((_, offset) => {
                  const i = start + offset;
                  return Object.fromEntries([
                    ...fields.map((k) => [k, expected.trace[k][i]]),
                    ...truth.map((k) => [k, expected.result[k][i]]),
                    ...Object.keys(expected.trace.processedMeans)
                      .sort()
                      .map((k) => [
                        "processedMeans." + k,
                        expected.trace.processedMeans[k][i],
                      ]),
                  ]);
                });
        assert.deepEqual(page.rows, wanted);
        if (start === 0) assert.deepEqual(s[section], page);
        readCount += page.rows.length;
      }
      assert.equal(readCount, n);
      counts[section] = readCount;
    }
    assert.equal(owner.export_json(), raw);
  } finally {
    owner.free();
  }
  records.push({
    recipe: c.recipe,
    ruleId: c.ruleId,
    rows: c.rows,
    counts,
    fullHandEnvelope: true,
    fullByteEqualInstalled0381: true,
    rawSha256: hash(raw),
    requestSha256: hash(request),
  });
  fs.writeFileSync(
    output + "/progress.json",
    JSON.stringify(records, null, 2) + "\n",
  );
  global.gc?.();
}
fs.writeFileSync(
  output + "/receipt.json",
  JSON.stringify(
    {
      records,
      sourceProof: installed,
      sourceCompressedCustodySha256: hash(
        fs.readFileSync(installed + "/compressed-body-custody.json"),
      ),
      noTimingClaim: true,
    },
    null,
    2,
  ) + "\n",
);

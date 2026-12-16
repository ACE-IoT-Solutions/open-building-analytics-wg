/** Direct extracted WASM functional proof; no timing or native-derived answers. */
import assert from "node:assert/strict";
import fs from "node:fs";
import { pathToFileURL } from "node:url";
import { fcuPerformance } from "./unitary-fcu-performance-fixtures";
import { fcuCapacity } from "./unitary-fcu-capacity-fixture";
async function main() {
  const [directory, output] = process.argv.slice(2);
  const roots = [
    directory,
    "/tmp/oba-fcu-owned-wire-wasm-20261216",
    "/tmp/oba-fcu-wasm-unicode-20261215",
    ...process.argv.slice(4),
  ];
  const apis = await Promise.all(
    roots.map(async (root) => {
      const api = await import(
        pathToFileURL(root + "/positive/browser/oba_wasm.js").href
      );
      api.initSync({
        module: fs.readFileSync(root + "/positive/browser/oba_wasm_bg.wasm"),
      });
      return api;
    }),
  );
  const receipts = [];
  for (const fixture of [
    ...[1, 2, 3, 4, 5].flatMap((slug) =>
      [0, 21].map((clock) => fcuPerformance(slug, clock)),
    ),
    fcuCapacity(),
  ]) {
    const owner = apis[0].evaluate_unitary_fcu_owned(
      fixture.ruleId,
      fixture.requestJson,
    );
    try {
      const raw = owner.export_json();
      assert.deepEqual(JSON.parse(raw), fixture.expected);
      for (const api of apis)
        assert.equal(
          api.run_unitary_fcu(fixture.ruleId, fixture.requestJson),
          raw,
        );
      const snapshot = JSON.parse(owner.snapshot_json());
      for (const section of ["rows", "segments"]) {
        const count =
          section === "rows" ? snapshot.rowCount : snapshot.segmentCount;
        const assembled = [];
        for (let start = 0; start < count; start += 200) {
          const page = JSON.parse(owner.window_json(section, start));
          assert.equal(page.start, start);
          assert.ok(page.rows.length <= 200);
          assembled.push(...page.rows);
        }
        const hand = fixture.expected;
        const expected =
          section === "segments"
            ? hand.trace.segments
            : Array.from({ length: count }, (_, i) =>
                Object.fromEntries([
                  ...[
                    "timestampUtc",
                    "state",
                    "transitionCount",
                    "rawReason",
                    "operatorSuppression",
                    "heldSeconds",
                  ].map((key) => [
                    key,
                    (hand.trace as unknown as Record<string, unknown[]>)[key][
                      i
                    ],
                  ]),
                  ...["raw", "unsuppressedConfirmed", "confirmed"].map(
                    (key) => [
                      key,
                      (hand.result as unknown as Record<string, unknown[]>)[
                        key
                      ][i],
                    ],
                  ),
                  ...Object.entries(hand.trace.processedMeans).map(
                    ([key, values]) => ["processedMeans." + key, values[i]],
                  ),
                ]),
              );
        assert.deepEqual(assembled, expected);
      }
      receipts.push({
        ruleId: fixture.ruleId,
        rows: snapshot.rowCount,
        segments: snapshot.segmentCount,
        completeHand: true,
        oldRawBytes: roots.length,
        allWindows: true,
      });
    } finally {
      owner.free();
    }
  }
  const current = JSON.parse(
    fs.readFileSync(directory + "/positive/observed.json", "utf8"),
  );
  for (const root of roots.slice(1)) {
    const prior = JSON.parse(
      fs.readFileSync(root + "/positive/observed.json", "utf8"),
    );
    assert.deepEqual(current.rows, prior.rows);
  }
  fs.writeFileSync(
    output,
    JSON.stringify(
      { receipts, canonicalPriorByteComparisons: 272 * (roots.length - 1) },
      null,
      2,
    ) + "\n",
  );
}
main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

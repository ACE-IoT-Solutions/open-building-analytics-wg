import { test } from "node:test";
import assert from "node:assert/strict";
import { editParameter } from "../src/lib/economizer/parameters";
import { inputGeometry } from "../src/lib/economizer/geometry";
import { literalCsv } from "../src/lib/economizer/examples";
import { csvFrame } from "../src/lib/economizer/transport";
import type { Observation } from "../src/lib/economizer/protocol";
test("continuous parameter edits preserve all untouched lexical tokens", () => {
  const raw =
    ' {"confirmationSeconds":-0.0,"pollSeconds":1e-07,"nested":{"x":"a,}\\\""}} ';
  assert.equal(
    editParameter(raw, "pollSeconds", "300.125"),
    ' {"confirmationSeconds":-0.0,"pollSeconds":300.125,"nested":{"x":"a,}\\\""}} ',
  );
  assert.match(
    editParameter('{"x":1e-07}', "pollSeconds", "-0.0"),
    /"x":1e-07,"pollSeconds":-0.0/,
  );
  assert.equal(
    JSON.parse(editParameter('{"x":1e-07}', "pollSeconds", "+003.125"))
      .pollSeconds,
    3.125,
  );
  assert.match(
    editParameter('{"x":1e-07}', "pollSeconds", "-.0"),
    /"x":1e-07,"pollSeconds":-0.0/,
  );
  assert.throws(() => editParameter("{}", "pollSeconds", "Infinity"));
  assert.throws(() => editParameter('{},"x":1', "pollSeconds", "300"));
});
test("observation display scaling survives extreme finite data and breaks missing runs", () => {
  const points = [-Number.MAX_VALUE, null, Number.MAX_VALUE, 0].map(
    (value, index) => ({
      index,
      timestamp: `broad-${index}`,
      values: { sensor: value },
      raw: false,
      confirmed: false,
    }),
  ) satisfies Observation[];
  const geometry = inputGeometry(points, "sensor");
  assert.equal(geometry.paths.length, 2);
  assert.equal(geometry.dots.length, 3);
  assert(
    geometry.dots.every(
      (dot) => Number.isFinite(dot.x) && Number.isFinite(dot.y),
    ),
  );
  assert(!geometry.paths.join("").match(/NaN|Infinity/));
  assert.equal(geometry.paths[0].split("L").length, 1);
});
test("literal example CSV transport preserves source cell strings and empty weather", () => {
  const rows = [
    {
      timestamp_utc: "0001-01-01T00:00:00.000001Z",
      equipment_id: "01",
      sensor: "-0.0",
      text: 'a,"b"',
    },
  ];
  const csv = literalCsv(rows);
  const frame = csvFrame(
    new TextEncoder().encode(csv).buffer,
    "timestamp_utc",
    "equipment_id",
  );
  assert.match(frame, /\[-0.0\]/);
  assert.equal(JSON.parse(frame).equipment_ids[0], "01");
  assert.equal(JSON.parse(frame).timestamps[0], rows[0].timestamp_utc);
  assert.deepEqual(
    JSON.parse(
      csvFrame(
        new TextEncoder().encode(literalCsv([])).buffer,
        "timestamp_utc",
        "",
        true,
      ),
    ),
    { timestamps: [], columns: {} },
  );
});

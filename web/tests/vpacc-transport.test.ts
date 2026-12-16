import { test } from "node:test";
import assert from "node:assert/strict";
import { csvFrame, presetCsv, requestJson } from "../src/lib/vpacc/transport";
import { geometry } from "../src/lib/vpacc/geometry";
import type { Row } from "../src/lib/vpacc/protocol";
const bytes = (text: string) => new TextEncoder().encode(text).buffer;
test("VPACC CSV occupancy follows declared grammar and preserves clocks/identities", () => {
  const binding = (kind: string) =>
    JSON.stringify({
      roles: { occupied: { column: "occupied" } },
      occupancyEncoding: { kind },
    });
  const text =
    "timestamp_utc,equipment_id,occupied,value\n0001-01-01T00:00:00.000001Z,01,true,-0.0\n0001-01-01T00:01:00.000001Z,1,1,0x10\n0001-01-01T00:02:00.000001Z,01, true ,1e999\n";
  const boolean = JSON.parse(csvFrame(bytes(text), binding("boolean")));
  assert.deepEqual(boolean.columns.occupied, [true, null, null]);
  assert.deepEqual(boolean.equipment_ids, ["01", "1", "01"]);
  assert.equal(boolean.timestamps[0], "0001-01-01T00:00:00.000001Z");
  assert(Object.is(boolean.columns.value[0], -0));
  assert.deepEqual(boolean.columns.value.slice(1), [null, null]);
  const numeric = JSON.parse(
    csvFrame(bytes(text), binding("numeric-zero-one")),
  );
  assert.deepEqual(numeric.columns.occupied, [null, 1, null]);
});
test("VPACC fragments retain number tokens and refuse envelope injection", () => {
  const text = requestJson(
    '{"x":-0.0}',
    '{"coverageFloor":1e-07}',
    '{"timestamps":[]}',
  );
  assert.match(text, /"x":-0.0/);
  assert.match(text, /1e-07/);
  assert.throws(() => requestJson('{},"params":{}', "{}", "{}"));
  assert.match(
    presetCsv(
      [{ timestamp_utc: "clock", equipment_id: "01", command: "0" }],
      [],
    ),
    /clock,01,0/,
  );
});
test("signed geometry breaks at native reset/unknown flags without overflow", () => {
  const rows = [0, 1, 2].map((index) => ({
    index,
    timestamp: "opaque",
    raw: null,
    confirmed: null,
    error: null,
    normalizedScore: null,
    upperCusum: index ? Number.MAX_VALUE : 0,
    lowerCusum: -Number.MAX_VALUE,
    rowReason: index === 1 ? "missing_required_input" : null,
    resetReasons: index === 1 ? ["clock_gap"] : [],
    occupiedState: "ready",
    occupiedElapsedMicroseconds: "0",
    upperCrossing: false,
    lowerCrossing: false,
  })) satisfies Row[];
  const value = geometry(rows, {
    upper: Number.MAX_VALUE,
    lower: -Number.MAX_VALUE,
  });
  assert(!/NaN|Infinity/.test(value.upper + value.lower));
  assert.equal((value.upper.match(/M/g) || []).length, 3);
  assert(Number.isFinite(value.y(Number.MAX_VALUE)));
});

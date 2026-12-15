import { test } from "node:test";
import assert from "node:assert/strict";
import {
  configJson,
  csvFrame,
  requestJson,
} from "../src/lib/economizer/transport";
const bytes = (value: string) => new TextEncoder().encode(value).buffer;
test("economizer CSV retains calendar clocks and exact identity labels with finite ASCII-only measurements", () => {
  const result = csvFrame(
    bytes(
      "clock,equipment,command,other\n0001-01-01T00:00:00.000001Z,01,-0,0x10\n0001-01-01T00:00:00.000002Z,1,1e2,Infinity",
    ),
    "clock",
    "equipment",
  );
  assert.match(result, /\[-0.0,100\]/);
  assert.deepEqual(JSON.parse(result), {
    timestamps: ["0001-01-01T00:00:00.000001Z", "0001-01-01T00:00:00.000002Z"],
    columns: { command: [-0, 100], other: [null, null] },
    equipment_ids: ["01", "1"],
  });
});
test("economizer fragments are independently framed and lexical numeric tokens survive", () => {
  const value = requestJson(
    '{"timestamps":[],"columns":{}}',
    '{"equipmentId":"01"}',
    '{"x":-0.0,"y":1e-07}',
  );
  assert.match(value, /"x":-0.0,"y":1e-07/);
  assert.throws(() => configJson('{},"params":{}', "{}", false));
  assert.throws(() => requestJson("{}", "{}", '{},"economizerBinding":{}'));
});
test("weather transport preserves unsorted duplicate clocks for native association", () => {
  const value = csvFrame(
    bytes(
      "clock,weather_service_air_temperature\n2026-01-02T00:00:00Z,1\n2026-01-01T00:00:00Z,2\n2026-01-01T00:00:00Z,3",
    ),
    "clock",
  );
  assert.deepEqual(
    JSON.parse(value).columns.weather_service_air_temperature,
    [1, 2, 3],
  );
});

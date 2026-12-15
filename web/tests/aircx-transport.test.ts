import { test } from "node:test";
import assert from "node:assert/strict";
import {
  exactJson,
  exampleFrame,
  csvFrame,
  requestJson,
} from "../src/lib/aircx/transport";
const bytes = (text: string) => new TextEncoder().encode(text).buffer;
test("C6 clock projection retains modern microseconds with integer arithmetic only", () => {
  const input = {
    columns: ["equipment_id"],
    blocks: [
      {
        startMicroseconds: "1767225600000001",
        stepMicroseconds: "300000001",
        repeat: 2,
        values: { equipment_id: "AHU-A" },
      },
    ],
  };
  const frame = exampleFrame(input);
  assert.deepEqual(
    frame.rows.map((row) => row.epochMicroseconds),
    ["1767225600000001", "1767225900000002"],
  );
});
test("C6 CSV preserves identities, raw clocks and invalid numeric evidence", () => {
  const input =
    "time,equipment_id,value\n2026-01-01T00:00:00.0000001Z,01,-0\n2026-01-01T00:01:00Z,1,1_000\n2026-01-01T00:02:00Z,1,١.٢\n";
  const json = csvFrame(bytes(input), "time", "utc", "equipment_id").json;
  assert.match(json, /"value":-0\.0/);
  const frame = JSON.parse(json);
  assert.equal(frame.rows[0].timestampUtc, "2026-01-01T00:00:00.0000001Z");
  assert.deepEqual(
    frame.rows.map(
      (row: { values: { equipment_id: string } }) => row.values.equipment_id,
    ),
    ["01", "1", "1"],
  );
  assert.deepEqual(
    frame.rows
      .slice(1)
      .map((row: { values: { value: string } }) => row.values.value),
    ["1_000", "١.٢"],
  );
});
test("C6 CSV never pads short rows or infers a clock or identity column", () => {
  assert.throws(
    () => csvFrame(bytes("t,id,x\n0,A\n"), "t", "micros", "id"),
    /row width/,
  );
  assert.throws(
    () => csvFrame(bytes("t,id\n0,A\n"), "absent", "micros", "id"),
    /clock column/,
  );
  assert.throws(
    () => csvFrame(bytes("t,id\n0,A\n"), "t", "micros", "absent"),
    /identity column/,
  );
});
test("C6 caller binding and parameter literal text is not normalized", () => {
  const binding = '{"equipmentId":"01"}',
    params = '{"minimumSamples":1e400,"margin":-0.0}';
  const request = requestJson('{"columns":[],"rows":[]}', binding, params);
  assert.ok(request.includes(params));
  assert.equal(exactJson({ zero: -0 }), '{"zero":-0.0}');
  assert.throws(() => requestJson("broken", binding, "{}"), /frame JSON/);
});

test("C6 native capabilities do not enter the alarm-series playground contract", async () => {
  const { nativeProfiles } = await import("../src/lib/playground/profiles");
  const { readFileSync } = await import("node:fs");
  const card = JSON.parse(
    readFileSync("../rules/aircx/hw.high-loop-pressure/card.yaml", "utf8"),
  );
  card.implementations.rust.status = "implemented";
  card.implementations.rust.path =
    "packages/rust/crates/oba-rules/src/aircx/mod.rs";
  assert.deepEqual(nativeProfiles([card]), []);
});

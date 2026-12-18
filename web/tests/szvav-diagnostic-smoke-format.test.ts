import assert from "node:assert/strict";
import test from "node:test";
import { smokeDisplay } from "../performance/szvav-diagnostic/smoke-projection";
test("independent snapshot display projects sorted native-wire object keys", () => {
  const original = { value: 20, ready: true, reason: null };
  assert.equal(
    smokeDisplay(original),
    '{"ready": true, "reason": null, "value": 20}',
  );
  assert.deepEqual(Object.keys(original), ["value", "ready", "reason"]);
});
test("nested object display preserves scalar types, array order and negative zero", () => {
  assert.equal(
    smokeDisplay({ z: [-0, null, "0"], a: { z: 1, a: false } }),
    '{"a": {"a": false, "z": 1}, "z": [-0.0, null, "0"]}',
  );
});

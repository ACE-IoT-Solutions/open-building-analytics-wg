import { test } from "node:test";
import assert from "node:assert/strict";
import { parseRoute } from "../src/lib/router.ts";
test("deep links preserve dotted rule identifiers", () => {
  assert.deepEqual(parseRoute("#rules/g36.mzvav.fc01"), {
    page: "rules",
    id: "g36.mzvav.fc01",
  });
  assert.deepEqual(parseRoute(""), { page: "rules", id: "" });
  assert.deepEqual(parseRoute("#learn/time/gaps"), {
    page: "learn",
    id: "time/gaps",
  });
});

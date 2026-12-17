import assert from "node:assert/strict";
import { test } from "node:test";
import { ChilledWaterStoreError } from "../src/lib/chilled-water/result-store";
import { rpcFailure } from "../src/lib/chilled-water/transport-error";

test("custom worker error codes survive the real structured-clone boundary", () => {
  const error = new ChilledWaterStoreError(
    "stale_snapshot",
    "Result was released.",
  );
  assert.equal((structuredClone(error) as { code?: string }).code, undefined);
  assert.deepEqual(structuredClone(rpcFailure(error)), {
    code: "stale_snapshot",
    message: "Result was released.",
  });
});
test("native refusals preserve their complete original envelope alongside the RPC label", () => {
  const nativeJson =
    '{"profileId":"original","error":{"code":"rule_identity","path":""}}';
  assert.deepEqual(
    structuredClone(
      rpcFailure({ code: "rule_identity", message: "Wrong rule.", nativeJson }),
    ),
    {
      code: "rule_identity",
      message: "Wrong rule.",
      nativeJson,
    },
  );
});
test("untyped failures receive a transport code without inventing native outcomes", () => {
  assert.deepEqual(structuredClone(rpcFailure(new Error("load failed"))), {
    code: "worker_transport",
    message: "Error: load failed",
  });
});

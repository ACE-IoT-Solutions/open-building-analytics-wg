/** RPC ownership mechanics only: fake worker never evaluates native/scientific input. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { MinimumOAEngine } from "../src/lib/minimum-oa/runtime";
class OwnedWorker {
  static latest: OwnedWorker;
  onmessage?: (event: { data: unknown }) => void;
  onerror?: (event: { message: string }) => void;
  sent: { id: number; type: string }[] = [];
  terminated = false;
  failSend = false;
  constructor() {
    OwnedWorker.latest = this;
  }
  postMessage(message: { id: number; type: string }) {
    if (this.failSend) throw new Error("owned clone failure");
    this.sent.push(message);
  }
  terminate() {
    this.terminated = true;
  }
  reply(data: unknown) {
    this.onmessage?.({ data });
  }
}
test("every RPC error invalidates current ownership and all pending calls", async () => {
  const original = Object.getOwnPropertyDescriptor(globalThis, "Worker");
  Object.defineProperty(globalThis, "Worker", {
    configurable: true,
    value: OwnedWorker,
  });
  try {
    let invalidations = 0;
    const engine = new MinimumOAEngine(() => {
      invalidations++;
    });
    const worker = OwnedWorker.latest;
    const first = engine.boot("openfdd.oa-1");
    const next = engine.evaluate("openfdd.oa-1", "fixture-not-science");
    const rejected = Promise.allSettled([first, next]);
    // Even an unknown/old response ID has cleared the worker's newest token.
    worker.reply({
      id: 999,
      error: { code: "stale_snapshot", message: "fixture" },
    });
    assert.deepEqual(
      (await rejected).map((row) => row.status),
      ["rejected", "rejected"],
    );
    assert.equal(invalidations, 1);
    const fresh = engine.boot("openfdd.oa-1");
    const id = worker.sent.at(-1)!.id;
    worker.reply({ id, result: { ready: true } });
    assert.deepEqual(await fresh, { ready: true });
    engine.close();
    worker.reply({ id, error: { code: "old_worker", message: "fixture" } });
    assert.equal(invalidations, 1);
    assert(worker.terminated);
  } finally {
    if (original) Object.defineProperty(globalThis, "Worker", original);
    else Reflect.deleteProperty(globalThis, "Worker");
  }
});
test("a send failure terminates the owner without an orphaned pending call", async () => {
  const original = Object.getOwnPropertyDescriptor(globalThis, "Worker");
  Object.defineProperty(globalThis, "Worker", {
    configurable: true,
    value: OwnedWorker,
  });
  try {
    let invalidations = 0;
    const engine = new MinimumOAEngine(() => {
      invalidations++;
    });
    OwnedWorker.latest.failSend = true;
    await assert.rejects(
      engine.evaluate("openfdd.oa-1", "fixture-not-science"),
      /clone failure/,
    );
    assert(OwnedWorker.latest.terminated);
    assert.equal(invalidations, 1);
    await assert.rejects(engine.boot("openfdd.oa-1"), /closed/);
    engine.close();
  } finally {
    if (original) Object.defineProperty(globalThis, "Worker", original);
    else Reflect.deleteProperty(globalThis, "Worker");
  }
});

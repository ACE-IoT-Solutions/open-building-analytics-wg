/** RPC ownership mechanics only: fake worker never evaluates native/scientific input. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { effectScope, shallowRef } from "vue";
import { bindMinimumOAOwnership } from "../src/lib/minimum-oa/ownership";
import { MinimumOAEngine } from "../src/lib/minimum-oa/runtime";
class OwnedWorker {
  static latest: OwnedWorker;
  onmessage?: (event: { data: unknown }) => void;
  onerror?: (event: { message: string }) => void;
  sent: { id: number; type: string }[] = [];
  terminated = false;
  retainedToken: string | undefined;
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
    this.retainedToken = undefined;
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
    assert(worker.terminated);
    await assert.rejects(engine.boot("openfdd.oa-1"), /closed/);
    const replacement = new MinimumOAEngine();
    const freshWorker = OwnedWorker.latest;
    assert.notEqual(freshWorker, worker);
    const fresh = replacement.boot("openfdd.oa-1");
    const id = freshWorker.sent.at(-1)!.id;
    freshWorker.reply({ id, result: { ready: true } });
    assert.deepEqual(await fresh, { ready: true });
    engine.close();
    worker.reply({ id, error: { code: "old_worker", message: "fixture" } });
    assert.equal(invalidations, 1);
    assert(worker.terminated);
    replacement.close();
  } finally {
    if (original) Object.defineProperty(globalThis, "Worker", original);
    else Reflect.deleteProperty(globalThis, "Worker");
  }
});
test("a delayed error destroys an already resolved owner and old token cannot export", async () => {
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
    const pending = engine.evaluate("openfdd.oa-1", "fixture-not-science");
    const id = worker.sent.at(-1)!.id;
    worker.retainedToken = "owned-fixture-token";
    worker.reply({
      id,
      result: { token: worker.retainedToken, resultJson: "fixture" },
    });
    const result = await pending;
    assert.equal(result.token, "owned-fixture-token");
    assert.equal(worker.retainedToken, result.token);
    worker.reply({
      id: id - 1,
      error: { code: "late_rpc", message: "fixture" },
    });
    assert(worker.terminated);
    assert.equal(worker.retainedToken, undefined);
    assert.equal(invalidations, 1);
    const sent = worker.sent.length;
    await assert.rejects(engine.export(result.token!), /closed/);
    assert.equal(worker.sent.length, sent);
    engine.close();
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

test("card replacement, availability loss and component scope disposal destroy ownership", () => {
  const original = Object.getOwnPropertyDescriptor(globalThis, "Worker");
  Object.defineProperty(globalThis, "Worker", {
    configurable: true,
    value: OwnedWorker,
  });
  const scope = effectScope();
  try {
    const card = shallowRef({ id: "openfdd.oa-1" });
    const declared = shallowRef(true);
    let engine: MinimumOAEngine | undefined = new MinimumOAEngine();
    let worker = OwnedWorker.latest;
    worker.retainedToken = "fixture-before-card-replacement";
    scope.run(() =>
      bindMinimumOAOwnership(
        () => card.value,
        () => declared.value,
        () => {
          engine?.close();
          engine = undefined;
        },
      ),
    );
    card.value = { id: "openfdd.oa-1" };
    assert(worker.terminated);
    assert.equal(worker.retainedToken, undefined);
    engine = new MinimumOAEngine();
    worker = OwnedWorker.latest;
    worker.retainedToken = "fixture-before-unavailable";
    declared.value = false;
    assert(worker.terminated);
    assert.equal(worker.retainedToken, undefined);
    declared.value = true;
    engine = new MinimumOAEngine();
    worker = OwnedWorker.latest;
    worker.retainedToken = "fixture-before-unmount";
    scope.stop();
    assert(worker.terminated);
    assert.equal(worker.retainedToken, undefined);
  } finally {
    scope.stop();
    if (original) Object.defineProperty(globalThis, "Worker", original);
    else Reflect.deleteProperty(globalThis, "Worker");
  }
});

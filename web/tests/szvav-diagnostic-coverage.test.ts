import { test } from "node:test";
import assert from "node:assert/strict";
import {
  installWorkerHooks,
  type WorkerTarget,
} from "../performance/szvav-diagnostic/worker-hooks";
import { replyOutcome } from "../performance/szvav-diagnostic/events";
import { validateBoundCapture } from "../performance/szvav-diagnostic/prefix";
const instanceId = "12345678-1234-4123-8123-123456789abc";
function fixture(outcome: "success" | "error" = "success") {
  let registered: ((event: unknown) => unknown) | null = null;
  let now = 0;
  const prototype = Object.defineProperty({}, "onmessage", {
    get: () => registered,
    set: (next) => {
      registered = next;
    },
  });
  const target = Object.assign(Object.create(prototype), {
    performance: { now: () => ++now, mark: () => {} },
    postMessage: () => {},
  }) as WorkerTarget;
  const observer = installWorkerHooks(target, instanceId);
  observer.load(() => undefined);
  target.onmessage = (event) => {
    const { id, type } = (event as { data: { id: number; type: string } }).data;
    const rpc = observer.rpc(id, type);
    rpc.begin("ready-await");
    rpc.end("ready-await");
    observer.readyObserved();
    if (outcome === "error") {
      rpc.span("release", () => {});
      target.postMessage({ id, error: { synthetic: true } });
      rpc.span("cleanup-local", () => {});
      return;
    }
    rpc.span("release", () => {});
    rpc.span("preflight", () => {});
    rpc.span("json-parse", () => {});
    if (type === "evaluate") {
      rpc.span("evaluate-owned", () => {});
      rpc.span("snapshot-json", () => {});
      rpc.span("json-parse", () => {});
    }
    target.postMessage({ id, result: null });
    rpc.span("cleanup-local", () => {});
  };
  const calls = [
    { instanceId, id: 1, type: outcome === "error" ? "window" : "boot" },
    { instanceId, id: 2, type: outcome === "error" ? "window" : "evaluate" },
  ];
  for (const call of calls) registered!({ data: call });
  const events = calls.flatMap((call) =>
    ["post-before", "post-after", "receive-before-client"].map((stage) => ({
      instanceId,
      rpcId: call.id,
      command: call.type,
      stage,
      sequence: 0,
      now: 0,
      outcome,
    })),
  );
  events.forEach((e, i) => {
    e.sequence = i + 1;
    e.now = i;
  });
  return {
    main: { instances: [instanceId], calls, events, errors: [], overflow: 0 },
    bindings: [
      { instanceId, targetId: "actual-target", capture: observer.capture },
    ],
    contract: calls.map((call) => ({ ...call, outcome })),
  };
}
for (const stage of [
  "evaluate-owned",
  "ready-await",
  "release",
  "preflight",
  "snapshot-json",
  "json-parse",
  "cleanup-local",
  "post-message",
]) {
  test("whole required pair removal HOLD: " + stage, () => {
    const f = fixture();
    const capture = f.bindings[0].capture;
    capture.events = capture.events.filter(
      (e) => !(e.rpcId === 2 && e.stage.startsWith(stage + ":")),
    );
    capture.events.forEach((e, i) => (e.sequence = i + 1));
    assert.throws(() =>
      validateBoundCapture(f.main, f.bindings, 1, f.contract),
    );
  });
}
for (const stage of ["post-before", "post-after", "receive-before-client"]) {
  test("whole main bound removal HOLD: " + stage, () => {
    const f = fixture();
    f.main.events = f.main.events.filter(
      (e) => !(e.rpcId === 2 && e.stage === stage),
    );
    f.main.events.forEach((e, i) => (e.sequence = i + 1));
    assert.throws(() =>
      validateBoundCapture(f.main, f.bindings, 1, f.contract),
    );
  });
}

test("complete required worker/main stage coverage succeeds", () => {
  const f = fixture();
  assert.equal(
    validateBoundCapture(f.main, f.bindings, 1, f.contract).completePrefix,
    true,
  );
});
test("reply outcome disagreement HOLD without reading any nested result", () => {
  const f = fixture();
  const reply = f.bindings[0].capture.events.find(
    (e) => e.rpcId === 2 && e.stage === "post-message:end",
  )!;
  reply.outcome = "error";
  assert.throws(
    () => validateBoundCapture(f.main, f.bindings, 1, f.contract),
    /outcome/,
  );
});

test("explicit error contract permits truly absent success stages, not invented evaluation", () => {
  const f = fixture("error");
  assert.equal(
    validateBoundCapture(f.main, f.bindings, 1, f.contract).completePrefix,
    true,
  );
  assert.ok(
    !f.bindings[0].capture.events.some((e) =>
      e.stage.startsWith("evaluate-owned:"),
    ),
  );
});
test("error reply cannot satisfy independently expected successful call", () => {
  const f = fixture("error");
  f.contract.forEach((c) => (c.outcome = "success"));
  assert.throws(
    () => validateBoundCapture(f.main, f.bindings, 1, f.contract),
    /outcome/,
  );
});

test("deleting one of two JSON parse pairs is still missing coverage", () => {
  const f = fixture();
  const events = f.bindings[0].capture.events;
  const start = events.findIndex(
    (e) => e.rpcId === 2 && e.stage === "json-parse:begin",
  );
  events.splice(start, 2);
  events.forEach((e, i) => (e.sequence = i + 1));
  assert.throws(
    () => validateBoundCapture(f.main, f.bindings, 1, f.contract),
    /required success/,
  );
});
test("reordered main reply bound HOLD even with every event present", () => {
  const f = fixture();
  [f.main.events[1].stage, f.main.events[2].stage] = [
    f.main.events[2].stage,
    f.main.events[1].stage,
  ];
  assert.throws(
    () => validateBoundCapture(f.main, f.bindings, 1, f.contract),
    /main RPC bound/,
  );
});

test("reply kind uses own presence, never native error/result getters or prototypes", () => {
  const error = {
    get error(): never {
      throw Error("nested error read");
    },
  };
  const result = {
    get result(): never {
      throw Error("nested result read");
    },
  };
  assert.equal(replyOutcome(error), "error");
  assert.equal(replyOutcome(result), "success");
  assert.equal(replyOutcome(Object.create(error)), "unknown");
  assert.equal(
    replyOutcome({ ...Object.getOwnPropertyDescriptors(error), result: null }),
    "unknown",
  );
});

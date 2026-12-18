import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  installWorkerHooks,
  type WorkerTarget,
} from "../performance/szvav-diagnostic/worker-hooks";
import { installMainIdentity } from "../performance/szvav-diagnostic/main-identity";
import {
  validateBoundCapture,
  validateCompletePrefix,
  validateInstrumentedStages,
} from "../performance/szvav-diagnostic/prefix";
import {
  transformWorker,
  originalWorker,
} from "../performance/szvav-diagnostic/transform";
const id = "12345678-1234-4123-8123-123456789abc";
const other = "12345678-1234-4123-8123-123456789abd";
function fake(instance = id, markingError = false) {
  let handler: ((...args: unknown[]) => unknown) | null = null;
  let clock = 0;
  const posted: unknown[][] = [];
  const marks: string[] = [];
  const result = Symbol("unchanged original post result");
  const prototype = Object.defineProperty({}, "onmessage", {
    get: () => handler,
    set: (next) => {
      handler = next;
    },
  });
  const target = Object.assign(Object.create(prototype), {
    performance: {
      now: () => ++clock,
      mark: (name: string) => {
        marks.push(name);
        if (markingError) throw Error("observer-only");
      },
    },
    postMessage: (...args: unknown[]) => {
      posted.push(args);
      return result;
    },
  }) as WorkerTarget;
  const observer = installWorkerHooks(target, instance);
  return {
    target,
    observer,
    marks,
    posted,
    result,
    dispatch: (receiver: unknown, event: unknown) =>
      Reflect.apply(handler!, receiver, [event]),
  };
}
function completed(instance = id) {
  const f = fake(instance);
  f.observer.load(() => true);
  f.target.onmessage = (event: unknown) => {
    const data = (event as { data: { id: number; type: string } }).data;
    const rpc = f.observer.rpc(data.id, data.type);
    rpc.begin("ready-await");
    rpc.end("ready-await");
    f.observer.readyObserved();
    rpc.span("release", () => {});
    rpc.span("preflight", () => {});
    rpc.span("json-parse", () => {});
    if (data.type === "evaluate") {
      rpc.span("evaluate-owned", () => {});
      rpc.span("snapshot-json", () => {});
      rpc.span("json-parse", () => {});
    }
    f.target.postMessage({ id: data.id, result: "literal-output" });
    rpc.span("cleanup-local", () => {});
  };
  f.dispatch(f.target, { data: { id: 1, type: "boot" } });
  f.dispatch(f.target, { data: { id: 2, type: "evaluate" } });
  return f;
}
test("synchronous prelude precedes first handler; this/arguments/return remain exact", () => {
  const f = fake();
  const receiver = {};
  const result = {};
  const payload = {
    id: 1,
    type: "evaluate",
    get requestJson(): never {
      throw Error("payload read");
    },
  };
  f.target.onmessage = function (this: unknown, event: unknown) {
    assert.equal(this, receiver);
    assert.equal((event as { data: unknown }).data, payload);
    return result;
  };
  assert.equal(f.dispatch(receiver, { data: payload }), result);
  assert.deepEqual(
    f.observer.capture.events.map((e) => e.stage),
    ["prelude-installed", "handler-registered", "handler-entry"],
  );
  f.target.onmessage = null;
  assert.equal(f.target.onmessage, null);
});
test("postMessage preserves exact message/options identity and does not traverse result", () => {
  const f = fake();
  const options = { transfer: [] };
  const message = {
    id: 1,
    get result(): never {
      throw Error("result traversal");
    },
  };
  assert.equal(f.target.postMessage(message, options), f.result);
  assert.equal(f.posted[0][0], message);
  assert.equal(f.posted[0][1], options);
});
test("span returns exact values including -0 and rethrows the original native string", () => {
  const f = fake();
  const rpc = f.observer.rpc(1, "evaluate");
  assert.ok(
    Object.is(
      rpc.span("snapshot-json", () => -0),
      -0,
    ),
  );
  const refusal = '{"error":{"code":"source_refusal"}}';
  assert.throws(
    () =>
      rpc.span("evaluate-owned", () => {
        throw refusal;
      }),
    (error) => error === refusal,
  );
  assert.deepEqual(
    f.observer.capture.events.slice(-2).map((e) => e.stage),
    ["evaluate-owned:begin", "evaluate-owned:end"],
  );
});
test("cold load returns original promise without then access; ready is first-observed only", () => {
  const f = fake();
  const thenable = {
    get then(): never {
      throw Error("added promise observer");
    },
  };
  assert.equal(
    f.observer.load(() => thenable),
    thenable,
  );
  f.observer.readyObserved();
  f.observer.readyObserved();
  assert.equal(
    f.observer.capture.events.filter((e) => e.stage === "native-ready-observed")
      .length,
    1,
  );
});
test("late installation refuses rather than inventing a missing prefix", () => {
  const f = fake();
  f.target.onmessage = () => undefined;
  assert.throws(() => installWorkerHooks(f.target, id), /after native handler/);
});
test("observer failures and bounded overflow never replace native return", () => {
  const f = fake(id, true);
  const result = {};
  assert.equal(
    f.observer.rpc(1, "clear").span("release", () => result),
    result,
  );
  assert.ok(f.observer.capture.errors.length);
  for (let i = 0; i < 5000; i++) f.observer.mark("synthetic");
  assert.equal(f.observer.capture.events.length, 4096);
  assert.ok(f.observer.capture.overflow);
});
test("full initial boot/evaluate prefix binds actual target UUIDs independently of ordering", () => {
  const a = completed(),
    b = completed(other);
  const calls = [id, other].flatMap((instanceId) => [
    { instanceId, id: 1, type: "boot" },
    { instanceId, id: 2, type: "evaluate" },
  ]);
  const bindings = [
    { instanceId: other, targetId: "actual-B", capture: b.observer.capture },
    { instanceId: id, targetId: "actual-A", capture: a.observer.capture },
  ];
  assert.deepEqual(
    validateBoundCapture(
      {
        instances: [id, other],
        calls,
        events: calls
          .flatMap((c) =>
            ["post-before", "post-after", "receive-before-client"].map(
              (stage) => ({
                instanceId: c.instanceId,
                rpcId: c.id,
                command: c.type,
                stage,
                sequence: 0,
                now: 0,
                outcome: "success" as const,
              }),
            ),
          )
          .map((e, i) => ({ ...e, sequence: i + 1, now: i })),
        errors: [],
        overflow: 0,
      },
      bindings,
      2,
      calls.map((c) => ({ ...c, outcome: "success" as const })),
    ),
    { workers: 2, calls: 4, completePrefix: true },
  );
});
test("missing first boot/evaluate, duplicate target, overflow and missing binding all HOLD", () => {
  const f = completed();
  const calls = [
    { instanceId: id, id: 1, type: "boot" },
    { instanceId: id, id: 2, type: "evaluate" },
  ];
  const binding = {
    instanceId: id,
    targetId: "actual-A",
    capture: f.observer.capture,
  };
  for (const rpcId of [1, 2]) {
    const capture = structuredClone(f.observer.capture);
    capture.events = capture.events.filter(
      (e) => !(e.stage === "handler-entry" && e.rpcId === rpcId),
    );
    capture.events.forEach((e, i) => (e.sequence = i + 1));
    assert.throws(
      () => validateCompletePrefix(calls, [{ ...binding, capture }]),
      /Missing RPC prefix/,
    );
  }
  assert.throws(
    () => validateCompletePrefix(calls, [binding, binding]),
    /Duplicate/,
  );
  assert.throws(
    () =>
      validateCompletePrefix(calls, [
        { ...binding, capture: { ...binding.capture, overflow: 1 } },
      ]),
    /Incomplete/,
  );
  assert.throws(
    () =>
      validateBoundCapture(
        { instances: [id], calls, events: [], errors: [], overflow: 0 },
        [],
        1,
        calls.map((c) => ({ ...c, outcome: "success" as const })),
      ),
    /binding/,
  );
});
test("diagnostic transform is exact-source reversible and leaves production file untouched", () => {
  const file = new URL(
    "../src/workers/unitarySZVAV.worker.ts",
    import.meta.url,
  );
  const source = readFileSync(file, "utf8");
  const transformed = transformWorker(source, "/prelude.ts", "/events.ts");
  assert.equal(originalWorker(transformed), source);
  assert.equal(readFileSync(file, "utf8"), source);
  assert.ok(
    transformed.startsWith(
      'import { observer as __observer } from "/prelude.ts";',
    ),
  );
  assert.ok(transformed.includes('__rpc.span("evaluate-owned"'));
  assert.throws(
    () => transformWorker(source + "\n", "/prelude.ts", "/events.ts"),
    /Unreviewed/,
  );
});
test("main UUID query binding precedes post and preserves payload identity/options", () => {
  const messages: unknown[][] = [];
  let actualUrl = "";
  class FakeWorker {
    constructor(script: string | URL) {
      actualUrl = String(script);
    }
    postMessage(...args: unknown[]) {
      messages.push(args);
    }
    addEventListener() {}
  }
  const scope = {
    Worker: FakeWorker,
    crypto: { randomUUID: () => id },
    location: { href: "http://localhost/" },
    performance: { now: () => 1, mark: () => {} },
  } as unknown as typeof window;
  const state = installMainIdentity(scope);
  const worker = new scope.Worker("/assets/unitarySZVAV.worker-ABC.js", {
    type: "module",
  });
  const payload = {
    id: 1,
    type: "evaluate",
    get requestJson(): never {
      throw Error("payload touched");
    },
  };
  worker.postMessage(payload);
  assert.equal(
    new URL(actualUrl).searchParams.get("__oba_szvav_diagnostic"),
    id,
  );
  assert.equal(messages[0][0], payload);
  assert.equal(state.calls[0].instanceId, id);
});

test("missing stage end stays incomplete and never becomes a private Rust timing", () => {
  const f = completed();
  f.observer.rpc(3, "evaluate").begin("evaluate-owned");
  assert.throws(
    () => validateInstrumentedStages(f.observer.capture),
    /Unclosed/,
  );
});

test("repeated parse spans have unique actual trace names with instance and sequence", () => {
  const f = fake();
  const rpc = f.observer.rpc(1, "evaluate");
  rpc.span("json-parse", () => 1);
  rpc.span("json-parse", () => 2);
  assert.equal(new Set(f.marks).size, 5);
  assert.ok(
    f.marks.slice(1).every((name) => name.startsWith(`SZDIAG|worker|${id}|1|`)),
  );
});
